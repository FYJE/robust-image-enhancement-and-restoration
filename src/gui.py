"""Tkinter desktop interface for scanned document enhancement."""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cv2
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image

from .histogram import histogram
from .image_analysis import intensity_statistics
from .pipeline import process


class EnhancementApp:
    def __init__(self, root):
        self.root = root
        root.title("Scanned Document Enhancement")
        root.geometry("1180x820")
        self.input_path = None
        self.original = None
        self.result = None
        self.details = {}

        controls = ttk.Frame(root, padding=8)
        controls.pack(fill="x")
        ttk.Button(controls, text="Load image", command=self.load_image).grid(row=0, column=0, padx=4)
        ttk.Label(controls, text="Algorithm").grid(row=0, column=1, padx=4)
        self.algorithm = tk.StringVar(value="Gamma")
        ttk.Combobox(controls, textvariable=self.algorithm, state="readonly", width=23,
                     values=["Gamma", "Contrast stretch", "Histogram equalization", "Mean", "Median",
                             "Gaussian", "Laplacian", "Sharpen", "Frequency low-pass",
                             "Frequency high-pass", "Frequency high-pass sharpen"]).grid(row=0, column=2, padx=4)
        self.gamma = self._field(controls, "Gamma", "0.7", 3)
        self.kernel = self._field(controls, "Kernel", "3", 5)
        self.sigma = self._field(controls, "Sigma", "1.0", 7)
        self.amount = self._field(controls, "Sharpen", "1.0", 9)
        ttk.Button(controls, text="Process", command=self.run).grid(row=0, column=11, padx=5)
        ttk.Button(controls, text="Save result", command=self.save_result).grid(row=0, column=12, padx=5)
        ttk.Label(controls, text="Frequency family").grid(row=1, column=0, padx=4, pady=5)
        self.family = tk.StringVar(value="Gaussian")
        ttk.Combobox(controls, textvariable=self.family, state="readonly", width=12,
                     values=["Ideal", "Butterworth", "Gaussian"]).grid(row=1, column=1, padx=4)
        self.cutoff = self._field(controls, "Cutoff D0", "30", 2, row=1)
        self.order = self._field(controls, "Order", "2", 4, row=1)

        self.status = tk.StringVar(value="Load a grayscale or color image to begin.")
        ttk.Label(root, textvariable=self.status, padding=(10, 3)).pack(fill="x")
        self.figure, self.axes = plt.subplots(2, 3, figsize=(12, 7), constrained_layout=True)
        self.canvas = FigureCanvasTkAgg(self.figure, master=root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=4)
        self.show_empty()

    @staticmethod
    def _field(parent, label, initial, column, row=0):
        ttk.Label(parent, text=label).grid(row=row, column=column)
        value = tk.StringVar(value=initial)
        ttk.Entry(parent, textvariable=value, width=7).grid(row=row, column=column + 1, padx=4)
        return value

    def show_empty(self):
        titles = ["Before", "After", "Intensity histogram", "Centered magnitude spectrum",
                  "Filter mask", "Filtered spectrum"]
        for axis, title in zip(self.axes.flat, titles):
            axis.clear()
            axis.set_title(title)
            axis.axis("off")
        self.canvas.draw_idle()

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff")])
        if not path:
            return
        image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            messagebox.showerror("Image error", "Could not read this image.")
            return
        self.input_path, self.original, self.result = Path(path), image, None
        self.status.set(f"Loaded {self.input_path.name} ({image.shape[1]} × {image.shape[0]}). "
                        f"Range {image.min()}–{image.max()}, mean {image.mean():.1f}, variance {image.var():.1f}.")
        self.draw(image, image, {})

    def run(self):
        if self.original is None:
            messagebox.showinfo("No image", "Load an image first.")
            return
        try:
            self.result, self.details = process(
                self.original, self.algorithm.get(), gamma=float(self.gamma.get()),
                kernel_size=int(self.kernel.get()), sigma=float(self.sigma.get()),
                cutoff=float(self.cutoff.get()), filter_family=self.family.get(),
                filter_order=int(self.order.get()), amount=float(self.amount.get()))
            self.draw(self.original, self.result, self.details)
            stats = intensity_statistics(self.result)
            self.status.set(f"{self.algorithm.get()} complete. Output range {stats['minimum']}–{stats['maximum']}; "
                            f"mean {stats['mean']:.1f}, variance {stats['variance']:.1f}.")
            self.save_intermediates()
        except (ValueError, cv2.error) as error:
            messagebox.showerror("Processing error", str(error))

    def draw(self, original, result, details):
        for axis in self.axes.flat:
            axis.clear()
        self.axes[0, 0].imshow(original, cmap="gray", vmin=0, vmax=255)
        self.axes[0, 0].set_title("Before")
        self.axes[0, 1].imshow(result, cmap="gray", vmin=0, vmax=255)
        self.axes[0, 1].set_title("After")
        before, _ = histogram(original)
        after, _ = histogram(result)
        histogram_axis = self.axes[0, 2]
        # Document scans have a dominant white-background peak. A logarithmic
        # display keeps that peak while making the lower-count gray levels visible.
        histogram_axis.semilogy(before + 1, label="Before", linewidth=1)
        histogram_axis.semilogy(after + 1, label="After", linewidth=1)
        histogram_axis.set_title("Intensity histogram (log scale)")
        histogram_axis.set_xlim(0, 255)
        histogram_axis.set_xlabel("Gray level", fontsize=8)
        histogram_axis.set_ylabel("Pixel count + 1", fontsize=8)
        histogram_axis.grid(True, alpha=0.25)
        histogram_axis.tick_params(labelsize=7)
        histogram_axis.legend(fontsize=8)
        spectrum = details.get("spectrum")
        if spectrum is None:
            spectrum = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(original))))
        self.axes[1, 0].imshow(spectrum, cmap="magma")
        self.axes[1, 0].set_title("Centered magnitude spectrum")
        if "mask" in details:
            self.axes[1, 1].imshow(details["mask"], cmap="gray", vmin=0, vmax=1)
            self.axes[1, 1].set_title("Frequency filter mask")
            self.axes[1, 2].imshow(details["filtered_spectrum"], cmap="magma")
            self.axes[1, 2].set_title("Filtered spectrum")
        else:
            self.axes[1, 1].text(0.5, 0.5, "No frequency mask for this method", ha="center", va="center")
            self.axes[1, 2].text(0.5, 0.5, "No filtered spectrum for this method", ha="center", va="center")
        for axis in self.axes.flat:
            if axis is not histogram_axis:
                axis.axis("off")
        self.canvas.draw_idle()

    def save_intermediates(self):
        if self.input_path is None or self.result is None:
            return
        folder = Path(__file__).resolve().parents[1] / "results" / "intermediate" / self.input_path.stem
        folder.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(folder / f"{self.algorithm.get().replace(' ', '_')}.png"), self.result)
        for name in ("spectrum", "mask", "filtered_spectrum"):
            if name in self.details:
                values = np.asarray(self.details[name], dtype=np.float32)
                scaled = cv2.normalize(values, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
                cv2.imwrite(str(folder / f"{name}.png"), scaled)

    def save_result(self):
        if self.result is None:
            messagebox.showinfo("No result", "Process an image before saving.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")])
        if path:
            Image.fromarray(self.result).save(path)
            self.status.set(f"Saved final image: {path}")


def launch():
    root = tk.Tk()
    EnhancementApp(root)
    root.mainloop()
