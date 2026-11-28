# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow>=11,<13"]
# ///
"""Кадрирует готовые диптихи и экспортирует соседние PNG."""
import argparse
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

from PIL import Image, ImageOps

CARD = (1080, 1350)
PAIR = (CARD[0] * 2, CARD[1])


def normalize(path):
    with Image.open(path) as raw:
        image = ImageOps.exif_transpose(raw).convert("RGB")
        relative_ratio = (image.width / image.height) / (PAIR[0] / PAIR[1])
        if not 0.91 <= relative_ratio <= 1.09:
            raise ValueError(f"{path.name}: кадр слишком далёк от 8:5, нужна новая генерация.")
        return ImageOps.fit(image, PAIR, method=Image.Resampling.LANCZOS)


def export(pairs, output):
    output.mkdir(parents=True, exist_ok=False)
    count = len(pairs) * 2
    panorama = Image.new("RGB", (CARD[0] * count, CARD[1]))
    preview = Image.new("RGB", (1500, 1260), "#f1edeb") if count == 6 else None
    with ZipFile(output / "slides.zip", "w", compression=ZIP_STORED) as archive:
        for pair_index, pair in enumerate(pairs):
            panorama.paste(pair, (pair_index * PAIR[0], 0))
            for side in range(2):
                left = side * CARD[0]
                card = pair.crop((left, 0, left + CARD[0], CARD[1]))
                index = pair_index * 2 + side
                path = output / f"{index + 1:02}.png"
                card.save(path)
                archive.write(path, path.name)
                if preview is not None:
                    tile = card.resize((500, 625), Image.Resampling.LANCZOS)
                    preview.paste(tile, (index % 3 * 500, index // 3 * 635))
    panorama.save(output / "panorama.png")
    if preview is None:
        preview = panorama.resize((1600, 500), Image.Resampling.LANCZOS)
    preview.save(output / "preview.jpg", quality=94, subsampling=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", type=Path, nargs="+", help="Два или три диптиха по порядку")
    parser.add_argument("output", type=Path, help="Новая папка результата")
    args = parser.parse_args()
    if len(args.pairs) not in (2, 3):
        parser.error("Передай два или три готовых диптиха и папку результата.")
    try:
        export([normalize(path) for path in args.pairs], args.output)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
