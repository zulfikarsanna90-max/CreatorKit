
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
from pathlib import Path


class CreatorKit:
    def __init__(self, root):
        self.root = root
        self.root.title("CreatorKit v0.1")
        self.root.geometry("850x720")
        self.root.configure(bg="#111827")

        self.image = None
        self.processed = None

        tk.Label(
            root, text="CreatorKit",
            font=("Segoe UI", 30, "bold"),
            bg="#111827", fg="white"
        ).pack(pady=(20, 5))

        tk.Label(
            root,
            text="Free & Open-Source Creator Toolkit",
            bg="#111827", fg="#9ca3af",
            font=("Segoe UI", 12)
        ).pack(pady=5)

        ttk.Button(
            root, text="Open Image",
            command=self.open_image
        ).pack(pady=12)

        self.preview = tk.Label(
            root, text="Select an image to begin",
            bg="#1f2937", fg="white"
        )
        self.preview.pack(pady=10, ipadx=15, ipady=15)

        self.preset = tk.StringVar(value="Original Size")

        ttk.Combobox(
            root, textvariable=self.preset,
            values=[
                "Original Size",
                "YouTube Thumbnail (1280x720)",
                "YouTube Shorts (1080x1920)",
                "Square Post (1080x1080)"
            ],
            state="readonly", width=40
        ).pack(pady=8)

        ttk.Button(
            root, text="Apply Resize",
            command=self.resize_image
        ).pack(pady=5)

        tk.Label(
            root, text="Export Quality",
            bg="#111827", fg="white"
        ).pack(pady=(10, 0))

        self.quality = tk.IntVar(value=85)

        ttk.Scale(
            root, from_=10, to=100,
            variable=self.quality,
            orient="horizontal", length=280
        ).pack(pady=5)

        self.format = tk.StringVar(value="JPEG")

        ttk.Combobox(
            root, textvariable=self.format,
            values=["JPEG", "PNG", "WEBP"],
            state="readonly"
        ).pack(pady=8)

        ttk.Button(
            root, text="Export Image",
            command=self.export_image
        ).pack(pady=10)

        self.status = tk.Label(
            root, text="Ready",
            bg="#111827", fg="#34d399"
        )
        self.status.pack(pady=5)

    def open_image(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("Images", "*.jpg *.jpeg *.png *.webp *.bmp")
            ]
        )

        if not path:
            return

        try:
            with Image.open(path) as img:
                self.image = ImageOps.exif_transpose(img).copy()

            self.processed = self.image.copy()
            self.show_preview()
            self.status.config(
                text=f"Loaded: {Path(path).name}"
            )

        except Exception as error:
            messagebox.showerror("Error", str(error))

    def show_preview(self):
        preview = self.processed.copy()
        preview.thumbnail((550, 280))
        self.photo = ImageTk.PhotoImage(preview)
        self.preview.config(image=self.photo, text="")

    def resize_image(self):
        if self.image is None:
            messagebox.showwarning(
                "Warning", "Open an image first."
            )
            return

        sizes = {
            "YouTube Thumbnail (1280x720)": (1280, 720),
            "YouTube Shorts (1080x1920)": (1080, 1920),
            "Square Post (1080x1080)": (1080, 1080)
        }

        size = sizes.get(self.preset.get())

        if size:
            self.processed = ImageOps.fit(
                self.image, size,
                method=Image.Resampling.LANCZOS
            )
        else:
            self.processed = self.image.copy()

        self.show_preview()

        width, height = self.processed.size
        self.status.config(text=f"Size: {width} x {height}")

    def export_image(self):
        if self.processed is None:
            messagebox.showwarning(
                "Warning", "Open an image first."
            )
            return

        fmt = self.format.get()
        extensions = {
            "JPEG": ".jpg",
            "PNG": ".png",
            "WEBP": ".webp"
        }

        path = filedialog.asksaveasfilename(
            defaultextension=extensions[fmt],
            filetypes=[(fmt, "*" + extensions[fmt])]
        )

        if not path:
            return

        try:
            output = self.processed.copy()

            if fmt == "JPEG":
                rgba = output.convert("RGBA")
                background = Image.new(
                    "RGB", rgba.size, "white"
                )
                background.paste(
                    rgba, mask=rgba.getchannel("A")
                )
                output = background

            if fmt == "PNG":
                output.save(path, format=fmt, optimize=True)
            else:
                output.save(
                    path, format=fmt,
                    quality=int(self.quality.get()),
                    optimize=True
                )

            size_kb = Path(path).stat().st_size / 1024

            self.status.config(
                text=f"Exported successfully: {size_kb:.1f} KB"
            )

            messagebox.showinfo(
                "Success", "Image exported successfully!"
            )

        except Exception as error:
            messagebox.showerror("Export Error", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = CreatorKit(root)
    root.mainloop()
