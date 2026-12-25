"""Local image processing for CreatorKit; no network or GUI dependencies."""
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps

PRESETS = {
    'Original size': None,
    'YouTube thumbnail (1280 × 720)': (1280, 720),
    'Shorts / Reels (1080 × 1920)': (1080, 1920),
    'Square post (1080 × 1080)': (1080, 1080),
    'Custom size': None,
}
FORMATS = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp'}
MAX_PIXELS = 40_000_000


def validate_size(size):
    w, h = size
    if not (1 <= w <= 10000 and 1 <= h <= 10000 and w*h <= MAX_PIXELS):
        raise ValueError('Use dimensions of 1–10,000 px and no more than 40 megapixels.')
    return w, h


def load_image(path):
    with Image.open(path) as source:
        if source.width * source.height > MAX_PIXELS:
            raise ValueError('Images larger than 40 megapixels are not supported.')
        image = ImageOps.exif_transpose(source).convert('RGBA')
    return image


def resize_image(image, size=None, mode='Fit (padding)'):
    if size is None:
        return image.copy()
    size = validate_size(size)
    image = image.convert('RGBA')
    if mode == 'Crop to fill':
        return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
    if mode == 'Stretch':
        return image.resize(size, Image.Resampling.LANCZOS)
    if mode != 'Fit (padding)':
        raise ValueError('Unknown resize mode.')
    fitted = ImageOps.contain(image, size, method=Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    canvas.paste(fitted, ((size[0]-fitted.width)//2, (size[1]-fitted.height)//2))
    return canvas


def encode_image(image, fmt='JPEG', quality=85):
    if fmt not in FORMATS:
        raise ValueError('Unsupported output format.')
    quality = int(quality)
    if not 1 <= quality <= 100:
        raise ValueError('Quality must be between 1 and 100.')
    output = image.convert('RGBA')
    if fmt == 'JPEG':
        white = Image.new('RGB', output.size, 'white')
        white.paste(output, mask=output.getchannel('A'))
        output = white
    buffer = BytesIO()
    options = {'optimize': True} if fmt == 'PNG' else {'quality': quality}
    output.save(buffer, format=fmt, **options)
    return buffer.getvalue()


def size_text(n):
    return f'{n/1024:.1f} KB' if n < 1024**2 else f'{n/1024**2:.2f} MB'


def save_image(path, data, source=None):
    path = Path(path)
    if source is not None:
        source = Path(source)
        if path.resolve() == source.resolve() or (path.exists() and path.samefile(source)):
            raise ValueError('Choose a different filename to protect the original image.')
    path.write_bytes(data)
