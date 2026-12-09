import importlib.util
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageChops

MODULE = Path(__file__).resolve().parents[1] / "watermark_photos.py"
spec = importlib.util.spec_from_file_location("watermark_photos", MODULE)
wm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wm)


class WatermarkTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "originals"
        self.output = self.root / "generated"
        self.source.mkdir()
        self.settings = wm.DEFAULTS.copy()

    def test_watermark_is_baked_in_and_original_is_unchanged(self):
        source = self.source / "sample.png"
        Image.new("RGB", (800, 600), "#507080").save(source)
        original_bytes = source.read_bytes()
        wm.generate(self.source, self.output, self.settings)
        with Image.open(source) as a, Image.open(self.output / source.name) as b:
            difference = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
            box = difference.getbbox()
            self.assertIsNotNone(box)
            self.assertGreater(box[0], 400)
            self.assertGreater(box[1], 450)
            self.assertLess(box[2], 800)
            self.assertLess(box[3], 600)
        self.assertEqual(source.read_bytes(), original_bytes)
        first_result = (self.output / source.name).read_bytes()
        wm.generate(self.source, self.output, self.settings)
        self.assertEqual(first_result, (self.output / source.name).read_bytes())

    def test_orientation_and_nested_names(self):
        folder = self.source / "conference 2026"
        folder.mkdir()
        exif = Image.Exif()
        exif[274] = 6
        Image.new("RGB", (800, 600), "black").save(folder / "photo.JPG", exif=exif)
        wm.generate(self.source, self.output, self.settings)
        with Image.open(self.output / "conference 2026/photo.JPG") as image:
            self.assertEqual(image.size, (600, 800))
            self.assertNotIn(274, image.getexif())

    def test_formats_transparency_and_source_deletion(self):
        for name in ["transparent.png", "photo.jpeg", "photo.webp"]:
            mode = "RGBA" if name.endswith("png") else "RGB"
            Image.new(mode, (120, 200)).save(self.source / name)
        self.assertEqual(wm.generate(self.source, self.output, self.settings), 3)
        with Image.open(self.output / "transparent.png") as image:
            self.assertEqual(image.getpixel((0, 0))[3], 0)
        (self.source / "photo.webp").unlink()
        wm.generate(self.source, self.output, self.settings)
        self.assertFalse((self.output / "photo.webp").exists())
        self.assertTrue((self.output / "transparent.png").exists())

    def test_invalid_config_and_image_fail(self):
        config = self.source / "watermark.json"
        config.write_text('{"opacity": 0}', encoding="utf-8")
        with self.assertRaises(ValueError):
            wm.read_settings(config)
        (self.source / "broken.jpg").write_bytes(b"not an image")
        with self.assertRaises(OSError):
            wm.generate(self.source, self.output, self.settings)

    def test_empty_input_and_unsafe_paths(self):
        self.assertEqual(wm.generate(self.source, self.output, self.settings), 0)
        with self.assertRaises(ValueError):
            wm.generate(self.source, self.source, self.settings)


if __name__ == "__main__":
    unittest.main()
