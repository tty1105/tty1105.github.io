"""Generate website copies from _photos without modifying the originals."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
DEFAULTS = {
    "text": "© Tianyu Tu",
    "opacity": 0.6,
    "font_size_ratio": 0.03,
    "margin_ratio": 0.025,
    "max_text_width_ratio": 0.45,
}
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def read_settings(path):
    values = DEFAULTS | (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
    if not isinstance(values["text"], str) or not values["text"].strip():
        raise ValueError("Watermark text must not be empty.")
    if "\n" in values["text"] or "\r" in values["text"]:
        raise ValueError("Watermark text must be a single line.")
    for key in ("opacity", "font_size_ratio", "margin_ratio", "max_text_width_ratio"):
        if not isinstance(values[key], (int, float)) or not 0 < values[key] <= 1:
            raise ValueError(f"{key} must be greater than 0 and at most 1.")
    return values


def render_photo(source, destination, settings):
    with Image.open(source) as original:
        if getattr(original, "n_frames", 1) != 1:
            raise ValueError(f"Animated files are not supported: {source}")
        image = ImageOps.exif_transpose(original).convert("RGBA")
    width, height = image.size
    margin = max(1, round(min(width, height) * settings["margin_ratio"]))
    available_width = min(width - 2 * margin, width * settings["max_text_width_ratio"])
    available_height = height - 2 * margin
    font_size = max(1, round(min(width, height) * settings["font_size_ratio"]))
    overlay = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(overlay)
    while True:
        font = ImageFont.truetype(FONT_PATH, font_size)
        stroke = max(1, round(font_size / 18))
        box = draw.textbbox((0, 0), settings["text"], font=font, stroke_width=stroke)
        if box[2] - box[0] <= available_width and box[3] - box[1] <= available_height:
            break
        if font_size <= 1:
            raise ValueError(f"Photo is too small for the watermark: {source}")
        font_size -= 1
    alpha = round(255 * settings["opacity"])
    draw.text(
        (width - margin - box[2], height - margin - box[3]),
        settings["text"],
        font=font,
        fill=(255, 255, 255, alpha),
        stroke_width=stroke,
        stroke_fill=(0, 0, 0, alpha),
    )
    result = Image.alpha_composite(image, overlay)
    # Drop EXIF, including location tags; orientation has already been applied.
    result.info.clear()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.suffix.lower() in {".jpg", ".jpeg"}:
        result.convert("RGB").save(destination, quality=95, subsampling=0)
    elif destination.suffix.lower() == ".webp":
        result.save(destination, quality=95, method=6)
    else:
        result.save(destination, optimize=True)


def generate(source_dir, output_dir, settings):
    source_dir, output_dir = source_dir.resolve(), output_dir.resolve()
    if source_dir == output_dir or source_dir in output_dir.parents or output_dir in source_dir.parents:
        raise ValueError("Input and output directories must be separate.")
    if not source_dir.is_dir():
        raise ValueError(f"Input directory does not exist: {source_dir}")
    sources = sorted(p for p in source_dir.rglob("*") if p.suffix.lower() in EXTENSIONS)
    expected = set()
    for source in sources:
        if source.is_symlink() or not source.is_file() or source_dir not in source.resolve().parents:
            raise ValueError(f"Photo must be a regular file inside the input directory: {source}")
        destination = output_dir / source.relative_to(source_dir)
        if destination.is_symlink() or output_dir not in destination.resolve().parents:
            raise ValueError(f"Unsafe output path: {destination}")
        render_photo(source, destination, settings)
        expected.add(destination)
        print(f"Watermarked: {source.relative_to(source_dir)}")
    # This folder is generated exclusively by this script.
    if output_dir.exists():
        for old in output_dir.rglob("*"):
            if old.is_file() and old.suffix.lower() in EXTENSIONS and old not in expected:
                old.unlink()
                print(f"Removed outdated photo: {old.relative_to(output_dir)}")
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("_photos"))
    parser.add_argument("--output", type=Path, default=Path("images/photos"))
    parser.add_argument("--config", type=Path, default=Path("_photos/watermark.json"))
    args = parser.parse_args()
    count = generate(args.source, args.output, read_settings(args.config))
    print(f"Prepared {count} watermarked photo(s).")


if __name__ == "__main__":
    main()
