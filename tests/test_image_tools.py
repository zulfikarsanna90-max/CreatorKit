import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from image_tools import load_image, resize_image, encode_image, save_image, validate_size


class ImageToolsTest(unittest.TestCase):
    def setUp(self):
        self.image = Image.new('RGBA', (400, 200), (10, 40, 120, 255))

    def test_original(self):
        self.assertEqual(resize_image(self.image).size, (400, 200))
        self.assertIsNot(resize_image(self.image), self.image)

    def test_crop(self):
        self.assertEqual(resize_image(self.image, (1280, 720), 'Crop to fill').size, (1280, 720))

    def test_pad(self):
        result = resize_image(self.image, (1080, 1920))
        self.assertEqual(result.size, (1080, 1920))
        self.assertEqual(result.getpixel((0,0))[3], 0)
        self.assertEqual(result.getpixel((540,960)), (10,40,120,255))

    def test_stretch(self):
        self.assertEqual(resize_image(self.image, (100,100), 'Stretch').size, (100,100))

    def test_invalid_dimensions(self):
        for size in [(0, 100), (10001, 1), (10000,10000)]:
            with self.subTest(size=size), self.assertRaises(ValueError):
                validate_size(size)

    def test_all_formats(self):
        for fmt in ['JPEG','PNG','WEBP']:
            with self.subTest(fmt=fmt):
                with Image.open(BytesIO(encode_image(self.image,fmt))) as decoded:
                    self.assertEqual(decoded.format,fmt)
                    self.assertEqual(decoded.size,self.image.size)

    def test_jpeg_white_background(self):
        transparent = Image.new('RGBA',(20,20),(0,0,0,0))
        with Image.open(BytesIO(encode_image(transparent,'JPEG'))) as decoded:
            self.assertEqual(decoded.getpixel((10,10)),(255,255,255))

    def test_png_transparency(self):
        transparent = Image.new('RGBA',(20,20),(0,0,0,0))
        with Image.open(BytesIO(encode_image(transparent,'PNG'))) as decoded:
            self.assertEqual(decoded.getpixel((10,10))[3],0)

    def test_quality(self):
        noisy = Image.effect_noise((300,300),80).convert('RGB')
        self.assertLess(len(encode_image(noisy,'JPEG',25)), len(encode_image(noisy,'JPEG',95)))

    def test_load_and_save(self):
        with TemporaryDirectory() as folder:
            original = Path(folder)/'original.png'
            self.image.save(original)
            image = load_image(original)
            output = Path(folder)/'export.jpg'
            data = encode_image(image,'JPEG')
            save_image(output,data,original)
            self.assertEqual(output.read_bytes(),data)
            with self.assertRaises(ValueError):
                save_image(original,data,original)

    def test_exif_orientation(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'rotated.jpg'
            img = Image.new('RGB',(80,40),'red')
            exif = img.getexif(); exif[274] = 6
            img.save(path,exif=exif)
            self.assertEqual(load_image(path).size,(40,80))


if __name__ == '__main__':
    unittest.main()
