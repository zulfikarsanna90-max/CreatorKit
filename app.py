"""CreatorKit v0.2 desktop interface."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageTk
from image_tools import (PRESETS, FORMATS, load_image, resize_image, encode_image,
                         size_text, save_image)

BG = '#101827'
PANEL = '#1b2738'
FIELD = '#29394e'
FG = '#eef4ff'
MUTED = '#a9bad0'
ACCENT = '#78dcca'

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
except ImportError:
    TkinterDnD = None


class CreatorKit:
    def __init__(self, root):
        self.root = root
        self.source = None
        self.original = None
        self.processed = None
        self.encoded = None
        self.encoded_format = None
        self.original_bytes = 0
        self.after_image = None
        self.photos = {}
        self.preview_job = None
        self.preset = tk.StringVar(value='Original size')
        self.mode = tk.StringVar(value='Fit (padding)')
        self.fmt = tk.StringVar(value='JPEG')
        self.quality = tk.DoubleVar(value=85)
        self.width = tk.StringVar(value='1280')
        self.height = tk.StringVar(value='720')
        self.status = tk.StringVar(value='Open an image to get started.')
        self.before_info = tk.StringVar(value='No image loaded')
        self.after_info = tk.StringVar(value='Apply settings to see export details')
        root.title('CreatorKit v0.2 • Image Studio')
        root.geometry('1080x690')
        root.minsize(760, 540)
        root.configure(bg=BG)
        self.setup_style()
        self.build_ui()
        self.update_controls()
        root.bind('<Control-o>', lambda e: self.open_image())
        root.bind('<Control-s>', lambda e: self.export())

    def setup_style(self):
        style = ttk.Style(self.root)
        style.theme_use('clam')
        style.configure('.', font=('Segoe UI', 10), background=PANEL, foreground=FG)
        style.configure('TButton', padding=(10, 7), background=FIELD, foreground=FG, borderwidth=0)
        style.map('TButton', background=[('active', '#3a506b')], foreground=[('disabled', MUTED)])
        style.configure('Accent.TButton', background=ACCENT, foreground=BG, font=('Segoe UI', 10, 'bold'))
        style.map('Accent.TButton', background=[('active', '#a5f1df')], foreground=[('disabled', '#718078')])
        style.configure('TCombobox', fieldbackground=FIELD, foreground=FG, arrowcolor=FG, padding=4)
        style.map('TCombobox', fieldbackground=[('readonly', FIELD)], foreground=[('readonly', FG)])
        style.configure('TEntry', fieldbackground=FIELD, foreground=FG, insertcolor=FG, padding=4)
        style.configure('Horizontal.TScale', background=PANEL, troughcolor=FIELD)
        self.root.option_add('*TCombobox*Listbox.background', FIELD)
        self.root.option_add('*TCombobox*Listbox.foreground', FG)

    def label(self, parent, text='', bg=PANEL, fg=FG, size=10, bold=False, **kwargs):
        return tk.Label(parent, text=text, bg=bg, fg=fg,
                        font=('Segoe UI', size, 'bold' if bold else 'normal'), **kwargs)

    def build_ui(self):
        header = tk.Frame(self.root, bg=BG, padx=18, pady=10)
        header.pack(fill='x')
        self.label(header, 'CreatorKit', BG, FG, 24, True).pack(side='left')
        self.label(header, ' / IMAGE STUDIO   v0.2', BG, MUTED, 10).pack(side='left', padx=6)
        ttk.Button(header, text='Open image  (Ctrl+O)', command=self.open_image).pack(side='right')
        footer = tk.Frame(self.root, bg=BG, padx=18, pady=8)
        footer.pack(side='bottom', fill='x')
        self.label(footer, bg=BG, fg=ACCENT, textvariable=self.status, anchor='w').pack(fill='x')
        body = tk.Frame(self.root, bg=BG, padx=12)
        body.pack(fill='both', expand=True)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)
        previews = tk.Frame(body, bg=BG)
        previews.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        previews.columnconfigure((0, 1), weight=1, uniform='preview')
        previews.rowconfigure(0, weight=1)
        self.canvases = {}
        for index, (key, title, info) in enumerate((('before','Original',self.before_info),('after','Export preview',self.after_info))):
            panel = tk.Frame(previews, bg=PANEL, padx=10, pady=10)
            panel.grid(row=0, column=index, sticky='nsew', padx=(0, 5) if index==0 else (5,0))
            self.label(panel, title, size=12, bold=True).pack(anchor='w')
            self.label(panel, fg=MUTED, textvariable=info, justify='left', wraplength=210).pack(anchor='w', pady=(3,8))
            canvas = tk.Canvas(panel, bg='#0b1220', highlightthickness=0, width=100, height=100)
            canvas.pack(fill='both', expand=True)
            canvas.bind('<Configure>', lambda e, k=key: self.draw_preview(k))
            self.canvases[key] = canvas
        controls = tk.Frame(body, bg=PANEL, padx=12, pady=9)
        controls.grid(row=0, column=1, sticky='nsew')
        self.label(controls, 'Export settings', size=14, bold=True).pack(anchor='w', pady=(0,4))
        def caption(text):
            self.label(controls, text, fg=MUTED).pack(anchor='w', pady=(6,2))
        def combo(var, values):
            c = ttk.Combobox(controls, textvariable=var, values=values, state='readonly', width=25)
            c.pack(fill='x')
            return c
        caption('Size preset')
        combo(self.preset, list(PRESETS)).bind('<<ComboboxSelected>>', lambda e: self.changed())
        dims = tk.Frame(controls, bg=PANEL)
        dims.pack(fill='x', pady=(4,0))
        self.w_entry = ttk.Entry(dims, textvariable=self.width, width=8)
        self.w_entry.pack(side='left', expand=True, fill='x')
        self.label(dims, ' × ').pack(side='left')
        self.h_entry = ttk.Entry(dims, textvariable=self.height, width=8)
        self.h_entry.pack(side='left', expand=True, fill='x')
        for entry in (self.w_entry, self.h_entry):
            entry.bind('<KeyRelease>', lambda e: self.mark_dirty())
        caption('Resize method')
        combo(self.mode, ['Fit (padding)', 'Crop to fill', 'Stretch']).bind('<<ComboboxSelected>>', lambda e: self.changed())
        caption('Format')
        combo(self.fmt, list(FORMATS)).bind('<<ComboboxSelected>>', lambda e: self.changed())
        self.quality_label = self.label(controls, 'Quality: 85%', fg=MUTED)
        self.quality_label.pack(anchor='w', pady=(6,2))
        self.quality_scale = ttk.Scale(controls, from_=10, to=100, variable=self.quality, command=self.quality_changed)
        self.quality_scale.pack(fill='x')
        ttk.Button(controls, text='Apply / update preview', command=self.apply).pack(fill='x', pady=(9,4))
        ttk.Button(controls, text='Export image  (Ctrl+S)', style='Accent.TButton', command=self.export).pack(fill='x', pady=(0,3))
        self.label(controls, 'Local processing • no uploads', fg=MUTED, size=9).pack(anchor='w', pady=(3,0))
        if TkinterDnD and hasattr(self.root, 'drop_target_register'):
            for canvas in self.canvases.values():
                try:
                    canvas.drop_target_register(DND_FILES)
                    canvas.dnd_bind('<<Drop>>', self.on_drop)
                except tk.TclError:
                    break
            else:
                self.status.set('Open an image or drag a file onto a preview.')

    def on_drop(self, event):
        paths = self.root.tk.splitlist(event.data)
        if paths:
            self.open_path(paths[0])
        return 'copy'

    def update_controls(self):
        state = 'normal' if self.preset.get() == 'Custom size' else 'disabled'
        for entry in (self.w_entry, self.h_entry):
            entry.configure(state=state)
        png = self.fmt.get() == 'PNG'
        self.quality_scale.configure(state='disabled' if png else 'normal')
        self.quality_label.configure(text='PNG: lossless' if png else f'Quality: {int(self.quality.get())}%')

    def mark_dirty(self):
        if self.original is not None:
            self.encoded = None
            self.after_info.set('Settings changed • apply to refresh')
            self.status.set('Click Apply or Export to use the new settings.')

    def changed(self):
        size = PRESETS[self.preset.get()]
        if size is not None:
            self.width.set(str(size[0])); self.height.set(str(size[1]))
        elif self.preset.get() == 'Original size' and self.original is not None:
            self.width.set(str(self.original.width)); self.height.set(str(self.original.height))
        self.update_controls()
        self.mark_dirty()

    def quality_changed(self, _=None):
        self.quality_label.configure(text=f'Quality: {int(self.quality.get())}%')
        self.mark_dirty()

    def open_image(self):
        path = filedialog.askopenfilename(filetypes=[('Images', '*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff'), ('All files', '*.*')])
        if path:
            self.open_path(path)

    def open_path(self, path):
        try:
            image = load_image(path)
            original_bytes = Path(path).stat().st_size
        except Exception as error:
            messagebox.showerror('Unable to open image', str(error), parent=self.root)
            return
        self.source = Path(path)
        self.original = image
        self.original_bytes = original_bytes
        self.preset.set('Original size')
        self.changed()
        self.before_info.set(f'{image.width} × {image.height} px • {size_text(original_bytes)}')
        self.draw_preview('before')
        self.apply()

    def draw_preview(self, key):
        canvas = self.canvases[key]
        canvas.delete('all')
        w, h = max(1, canvas.winfo_width()), max(1, canvas.winfo_height())
        image = self.original if key == 'before' else self.after_image
        if image is None:
            canvas.create_text(w/2,h/2,text='Open an image' if key=='before' else 'Preview appears here',fill=MUTED,font=('Segoe UI',10),width=max(50,w-16))
            return
        thumb = image.copy()
        thumb.thumbnail((max(1,w-16), max(1,h-16)), Image.Resampling.LANCZOS)
        # Composite transparent previews on a neutral background for visibility.
        rgba = thumb.convert('RGBA')
        back = Image.new('RGBA', rgba.size, '#64748b')
        thumb = Image.alpha_composite(back, rgba).convert('RGB')
        self.photos[key] = ImageTk.PhotoImage(thumb)
        canvas.create_image(w/2,h/2,image=self.photos[key])

    def apply(self):
        if self.original is None:
            messagebox.showinfo('CreatorKit', 'Open an image first.', parent=self.root)
            return False
        try:
            size = PRESETS[self.preset.get()]
            if self.preset.get() == 'Custom size':
                size = (int(self.width.get()), int(self.height.get()))
            processed = resize_image(self.original, size, self.mode.get())
            fmt = self.fmt.get()
            encoded = encode_image(processed, fmt, int(self.quality.get()))
            with Image.open(BytesIO(encoded)) as preview:
                # Store a bounded preview rather than another full-resolution image.
                preview.thumbnail((1200,1200), Image.Resampling.LANCZOS)
                after = preview.convert('RGBA')
        except Exception as error:
            self.encoded = None
            self.status.set('Cannot apply settings. Check the selected dimensions.')
            messagebox.showerror('Processing error', str(error), parent=self.root)
            return False
        self.processed, self.encoded, self.encoded_format, self.after_image = processed, encoded, fmt, after
        diff = (1-len(encoded)/max(1,self.original_bytes))*100
        comparison = f'{abs(diff):.1f}% {"smaller" if diff >= 0 else "larger"}'
        self.after_info.set(f'{processed.width} × {processed.height} px • {size_text(len(encoded))}\n{comparison} than input')
        self.draw_preview('after')
        self.status.set(f'Ready to export {fmt} • {comparison} than input')
        return True

    def export(self):
        if not self.apply():
            return
        ext = FORMATS[self.encoded_format]
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=ext,
            initialfile=self.source.stem+'-creatorkit'+ext,
            filetypes=[(self.encoded_format,'*'+ext)])
        if not path:
            return
        try:
            if Path(path).suffix.lower() not in ({'.jpg','.jpeg'} if ext=='.jpg' else {ext}):
                raise ValueError('Use the extension matching the selected export format.')
            save_image(path, self.encoded, self.source)
        except Exception as error:
            messagebox.showerror('Export error', str(error), parent=self.root)
            return
        self.status.set(f'Saved {Path(path).name} • {size_text(len(self.encoded))}')
        messagebox.showinfo('Export complete', f'Saved {Path(path).name}', parent=self.root)


def create_root():
    if TkinterDnD is not None:
        try:
            return TkinterDnD.Tk()
        except (RuntimeError, tk.TclError):
            pass
    return tk.Tk()


if __name__ == '__main__':
    root = create_root()
    CreatorKit(root)
    root.mainloop()
