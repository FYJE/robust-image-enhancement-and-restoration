"""Import 30 clean source pages from the official NIST SD6 archive."""
import csv
import hashlib
import io
import random
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "clean_reference"
ARCHIVE_URL = "https://s3.amazonaws.com/nist-srd/SD6/sd06.zip"
ARCHIVE_SIZE = 969640744
SOURCE_PAGE = "https://www.nist.gov/srd/nist-special-database-6"


class RangeReader(io.RawIOBase):
    """Read ZIP members with HTTP byte ranges instead of downloading the full ZIP."""

    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.position = 0
        self.block_size = 2 * 1024 * 1024
        self.cached_start = -1
        self.cached_data = b""

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.position = offset
        elif whence == io.SEEK_CUR:
            self.position += offset
        elif whence == io.SEEK_END:
            self.position = self.size + offset
        return self.position

    def read(self, size=-1):
        if size < 0:
            size = self.size - self.position
        size = min(size, self.size - self.position)
        if size <= 0:
            return b""
        pieces = []
        remaining = size
        while remaining:
            start = (self.position // self.block_size) * self.block_size
            if start != self.cached_start:
                end = min(self.size, start + self.block_size) - 1
                request = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}"})
                for attempt in range(5):
                    try:
                        with urllib.request.urlopen(request, timeout=60) as response:
                            if response.status != 206:
                                raise OSError("NIST archive server did not honor a byte-range request.")
                            self.cached_data = response.read()
                        self.cached_start = start
                        break
                    except (urllib.error.URLError, TimeoutError, OSError):
                        if attempt == 4:
                            raise
                        time.sleep(1 + attempt)
            offset = self.position - self.cached_start
            part = self.cached_data[offset:offset + remaining]
            if not part:
                break
            pieces.append(part)
            self.position += len(part)
            remaining -= len(part)
        return b"".join(pieces)


def import_images(seed=2026, test_count=10):
    if test_count != 10:
        raise ValueError("The project split must contain exactly 10 held-out sources.")

    with zipfile.ZipFile(RangeReader(ARCHIVE_URL, ARCHIVE_SIZE)) as archive:
        submissions = {}
        for member in archive.infolist():
            parts = member.filename.split("/")
            if len(parts) == 5 and parts[2] == "sfrs2_0" and parts[4].endswith(".png"):
                submissions.setdefault(parts[3], []).append(member.filename)

        rng = random.Random(seed)
        submission_ids = sorted(rng.sample(sorted(submissions), 30))
        selected = []
        for submission_id in submission_ids:
            member = rng.choice(sorted(submissions[submission_id]))
            selected.append((submission_id, member))

        test_ids = set(rng.sample([member.rsplit("/", 1)[-1][:-4] for _, member in selected], test_count))
        rows = []
        split_rows = []
        for submission_id, member in selected:
            image_id = member.rsplit("/", 1)[-1][:-4]
            split = "test" if image_id in test_ids else "development"
            image_bytes = archive.read(member)
            digest = hashlib.sha256(image_bytes).hexdigest()
            filename = f"{image_id}.png"
            destination = DATA / "original" / split / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(image_bytes)
            rows.append({
                "image_id": image_id,
                "original_filename": filename,
                "source_dataset": "NIST Special Database 6 (SFRS2)",
                "source_submission": submission_id,
                "source_member": member,
                "source_url": SOURCE_PAGE,
                "archive_url": ARCHIVE_URL,
                "terms": "NIST official free download; no separate image license statement located; confirm rights before redistribution",
                "clean_reference_available": "yes",
                "reference_quality_note": "Original NIST binary PNG prior to this project’s controlled degradations; synthesized form page, not an optical scan",
                "is_real_degraded": "no",
                "split": split,
                "degradation_type": "clean_reference",
                "degradation_parameters": "",
                "random_seed": "",
                "clean_filename": filename,
                "degraded_filename": "",
                "sha256": digest,
            })
            split_rows.append({"source_id": image_id, "source_submission": submission_id,
                               "split": split, "seed": seed})

    manifest = DATA / "manifest.csv"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    split_path = DATA / "splits" / "source_split.csv"
    split_path.parent.mkdir(parents=True, exist_ok=True)
    with split_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=split_rows[0].keys())
        writer.writeheader()
        writer.writerows(split_rows)
    return len(rows), sum(row["split"] == "development" for row in rows), len(test_ids)


if __name__ == "__main__":
    total, development, test = import_images()
    print(f"Imported {total} sources: {development} development, {test} held out.")
