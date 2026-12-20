"""Create a temporary contact sheet for report page inspection."""
from pathlib import Path
import sys
from PIL import Image


folder = Path(__file__).resolve().parents[1] / "report" / "rendered"
prefix = sys.argv[1] if len(sys.argv) > 1 else "page-"
pages = [path for path in folder.glob(f"{prefix}*.png")
         if path.stem[len(prefix):].isdigit()]
pages.sort(key=lambda path: int(path.stem[len(prefix):]))
sheet = Image.new("RGB", (918, 1188), "#bbbbbb")
for index, path in enumerate(pages):
    image = Image.open(path).convert("RGB")
    image.thumbnail((306, 396))
    x = index % 3 * 306 + (306 - image.width) // 2
    y = index // 3 * 396 + (396 - image.height) // 2
    sheet.paste(image, (x, y))
sheet.save(folder / f"{prefix.rstrip('-')}-contact.png")
