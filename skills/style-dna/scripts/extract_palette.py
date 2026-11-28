#!/usr/bin/env python3
"""extract_palette.py — извлечение доминирующей палитры из изображения(ий).

Работает только на stdlib + Pillow (без sklearn). Кластеризация цветов —
через встроенный квантователь Pillow (FASTOCTREE), доли считаются по getdata().

Примеры:
    python3 extract_palette.py poster.png
    python3 extract_palette.py poster.png --colors 6 --json
    python3 extract_palette.py slides/*.png --json
    python3 extract_palette.py ./reference --colors 8

На выходе — список цветов, отсортированный по убыванию площади, каждый:
    {hex, rgb:[r,g,b], pct, role_guess}
role_guess — эвристическая ГИПОТЕЗА роли (bg/paper/accent/text/neutral).
"""

import argparse
import glob
import json
import os
import sys
from collections import Counter

# --- Pillow с понятным сообщением, если не установлен ---
try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.stderr.write(
        "Нужен Pillow. Установи: pip install Pillow\n"
    )
    sys.exit(1)


THUMB_SIZE = 400          # максимальная сторона уменьшенной копии (px)
DOMINANT_PCT = 25.0       # доля, с которой цвет считаем «доминирующим»
ACCENT_MAX_PCT = 15.0     # акцент — насыщенный, но малый по площади


def luma(r, g, b):
    """Воспринимаемая яркость 0..255 (Rec. 601)."""
    return 0.299 * r + 0.587 * g + 0.114 * b


def saturation(r, g, b):
    """Насыщенность 0..1 (как в HSV: (max - min) / max)."""
    mx = max(r, g, b)
    mn = min(r, g, b)
    if mx == 0:
        return 0.0
    return (mx - mn) / mx


def to_hex(rgb):
    """(r, g, b) → '#rrggbb'."""
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def collect_pixels(paths, n_colors):
    """Открывает картинки, уменьшает, квантует каждую и собирает общий счётчик.

    Возвращает Counter{ (r,g,b): count }, агрегированный по всем картинкам.
    """
    counter = Counter()
    used = 0
    for path in paths:
        try:
            img = Image.open(path).convert("RGB")
        except Exception as exc:  # битый файл — пропускаем, но сообщаем
            sys.stderr.write(f"Пропускаю {path}: {exc}\n")
            continue
        # уменьшаем, чтобы считать быстро — детали палитры не теряются
        img.thumbnail((THUMB_SIZE, THUMB_SIZE))
        # квантуем до n_colors через быстрый октодерев-метод
        q = img.quantize(colors=n_colors, method=Image.FASTOCTREE)
        # вернёмся в RGB, чтобы getdata() дал реальные цвета палитры
        rgb = q.convert("RGB")
        counter.update(rgb.getdata())
        used += 1
    return counter, used


def guess_roles(colors):
    """Добавляет каждому цвету поле role_guess (эвристика-гипотеза).

    colors — список dict с ключами hex, rgb, pct (отсортирован по pct убыв.).
    Правила:
      • самый большой по площади → bg; тёмный (luma<60) → bg-dark,
        светлый (luma>200) → paper, иначе bg;
      • насыщенный (sat>0.5) и малый по площади (pct<ACCENT_MAX_PCT) → accent;
      • очень тёмный малый цвет → text;
      • остальное → neutral.
    Это ГИПОТЕЗА — финальные роли назначает человек/dna.json.
    """
    if not colors:
        return colors
    biggest = colors[0]
    for i, c in enumerate(colors):
        r, g, b = c["rgb"]
        L = luma(r, g, b)
        S = saturation(r, g, b)
        pct = c["pct"]

        if c is biggest:
            if L < 60:
                role = "bg-dark"
            elif L > 200:
                role = "paper"
            else:
                role = "bg"
        elif S > 0.5 and pct < ACCENT_MAX_PCT:
            role = "accent"
        elif L < 60 and pct < ACCENT_MAX_PCT:
            role = "text"
        elif L > 200:
            role = "paper"
        else:
            role = "neutral"
        c["role_guess"] = role
    return colors


def build_palette(counter, n_colors):
    """Из счётчика пикселей строит палитру (топ n_colors по площади)."""
    total = sum(counter.values())
    if total == 0:
        return []
    colors = []
    for rgb, count in counter.most_common(n_colors):
        pct = round(100.0 * count / total, 2)
        colors.append({
            "hex": to_hex(rgb),
            "rgb": [rgb[0], rgb[1], rgb[2]],
            "pct": pct,
        })
    # на всякий случай пересортируем по доле убыв.
    colors.sort(key=lambda c: c["pct"], reverse=True)
    return guess_roles(colors)


def expand_paths(raw_paths):
    """Разворачивает пути: файлы, glob-маски, папки (рекурсивно по картинкам)."""
    exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tiff")
    result = []
    for p in raw_paths:
        if os.path.isdir(p):
            # папка — берём все картинки внутри
            for name in sorted(os.listdir(p)):
                if name.lower().endswith(exts):
                    result.append(os.path.join(p, name))
        elif any(ch in p for ch in "*?[") and not os.path.exists(p):
            # glob-маска (если оболочка не развернула сама)
            result.extend(sorted(glob.glob(p)))
        else:
            result.append(p)
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Извлечь доминирующую палитру из изображения(ий) через Pillow."
    )
    parser.add_argument(
        "image_path", nargs="+",
        help="путь(и) к изображению, glob-маска или папка с картинками",
    )
    parser.add_argument(
        "--colors", type=int, default=8,
        help="сколько цветов в палитре (по умолчанию 8)",
    )
    parser.add_argument(
        "--json", action="store_true",
        help="вывести результат в JSON",
    )
    args = parser.parse_args()

    paths = expand_paths(args.image_path)
    if not paths:
        sys.stderr.write("Не нашёл ни одного изображения по указанным путям.\n")
        sys.exit(1)

    counter, used = collect_pixels(paths, args.colors)
    if used == 0:
        sys.stderr.write("Ни одно изображение не удалось открыть.\n")
        sys.exit(1)

    palette = build_palette(counter, args.colors)

    if args.json:
        out = {
            "sources": paths,
            "images_used": used,
            "colors": palette,
            "note": "role_guess — эвристическая гипотеза, не финальная роль",
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    # человекочитаемый вывод
    print(f"Источников: {used} (из {len(paths)})")
    print(f"Цветов в палитре: {len(palette)}")
    print("—" * 40)
    for c in palette:
        print(f"  {c['hex']}  {c['pct']:5.1f}%  → {c['role_guess']} (гипотеза)")
    print("—" * 40)
    print("role_guess — это гипотеза эвристики, проверь глазами.")


if __name__ == "__main__":
    main()
