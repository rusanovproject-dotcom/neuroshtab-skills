#!/usr/bin/env python3
"""save_style.py — создаёт запись стиля в библиотеке дизайна.

Складывает референсы, dna.json и style.md в папку <library>/<slug>/,
пишет meta.yaml и дописывает строку в <library>/INDEX.md (идемпотентно).

Только stdlib (json, datetime, shutil) — без внешних зависимостей.

Примеры:
    python3 save_style.py --slug noir-collage \\
        --reference shot1.png shot2.jpg \\
        --dna noir.json --style-md noir.md

    python3 save_style.py --slug warm-paper --library ./design-library \\
        --reference paper.png --date 2026-06-02
"""

import argparse
import json
import os
import shutil
import sys
from datetime import date


def slugify_ok(slug):
    """Грубая проверка slug — латиница/цифры/дефис/подчёркивание."""
    return bool(slug) and all(ch.isalnum() or ch in "-_" for ch in slug)


def load_dna(dna_path):
    """Читает dna.json, если задан. Возвращает dict (или пустой)."""
    if not dna_path:
        return {}
    try:
        with open(dna_path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:
        sys.stderr.write(f"Не смог прочитать dna.json ({dna_path}): {exc}\n")
        return {}


def dna_get(dna, *keys, default=None):
    """Достаёт первое непустое значение по списку возможных ключей."""
    for k in keys:
        if k in dna and dna[k] not in (None, "", []):
            return dna[k]
    return default


def first_hexes(dna, n=4):
    """Достаёт первые n hex-цветов из палитры внутри dna (разные форматы)."""
    palette = dna_get(dna, "palette", "colors", default=[])
    hexes = []
    if isinstance(palette, dict):
        # формат вида {"bg": "#111", "accent": "#f00", ...}
        palette = list(palette.values())
    if isinstance(palette, list):
        for item in palette:
            if isinstance(item, str) and item.startswith("#"):
                hexes.append(item)
            elif isinstance(item, dict):
                h = item.get("hex")
                if h:
                    hexes.append(h)
            if len(hexes) >= n:
                break
    return hexes[:n]


def copy_references(refs, ref_dir):
    """Копирует референсы как slide-1.<ext>, slide-2.<ext> ... Сохраняет расширение."""
    os.makedirs(ref_dir, exist_ok=True)
    saved = []
    for i, src in enumerate(refs, start=1):
        if not os.path.isfile(src):
            sys.stderr.write(f"Референс не найден, пропускаю: {src}\n")
            continue
        ext = os.path.splitext(src)[1] or ".png"
        dst = os.path.join(ref_dir, f"slide-{i}{ext}")
        shutil.copy2(src, dst)
        saved.append(dst)
    return saved


def write_meta(style_dir, slug, dna, captured, source_type, version):
    """Пишет meta.yaml вручную (без PyYAML) — простые скалярные поля."""
    meta_path = os.path.join(style_dir, "meta.yaml")
    lines = [
        f"slug: {slug}",
        f"captured: {captured}",
        f"source_type: {source_type}",
        f"version: {version}",
    ]
    name = dna_get(dna, "name", "title")
    if name:
        lines.insert(1, f"name: {name}")
    with open(meta_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return meta_path


INDEX_HEADER = (
    "# Библиотека стилей\n\n"
    "| slug | name | палитра | источник | дата | confidence |\n"
    "| --- | --- | --- | --- | --- | --- |\n"
)


def upsert_index(library, slug, dna, source_type, captured):
    """Дописывает/обновляет строку в INDEX.md. Идемпотентно по slug."""
    index_path = os.path.join(library, "INDEX.md")
    name = dna_get(dna, "name", "title", default=slug)
    palette = " ".join(first_hexes(dna, 4)) or "—"
    confidence = dna_get(dna, "confidence", default="—")
    row = f"| {slug} | {name} | {palette} | {source_type} | {captured} | {confidence} |"

    # читаем существующий индекс (или создаём из шапки)
    if os.path.isfile(index_path):
        with open(index_path, "r", encoding="utf-8") as fh:
            content = fh.read()
    else:
        content = INDEX_HEADER

    lines = content.splitlines()
    replaced = False
    for i, line in enumerate(lines):
        # строка стиля начинается с "| <slug> |"
        if line.strip().startswith(f"| {slug} |"):
            lines[i] = row
            replaced = True
            break

    if not replaced:
        # гарантируем, что шапка на месте; если нет — добавим
        if "| slug |" not in content:
            lines = INDEX_HEADER.rstrip("\n").splitlines()
        lines.append(row)

    with open(index_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines).rstrip("\n") + "\n")
    return index_path, replaced


def main():
    parser = argparse.ArgumentParser(
        description="Создать запись стиля в библиотеке дизайна."
    )
    parser.add_argument("--slug", required=True, help="идентификатор стиля (латиница-дефис)")
    parser.add_argument("--library", default="./design-library", help="папка библиотеки")
    parser.add_argument("--reference", nargs="*", default=[], help="изображения-референсы")
    parser.add_argument("--dna", help="готовый dna.json (копируется в папку стиля)")
    parser.add_argument("--style-md", dest="style_md", help="style.md (опционально)")
    parser.add_argument("--date", help="дата записи YYYY-MM-DD (иначе из dna/сегодня)")
    parser.add_argument("--version", default="1", help="версия стиля (по умолчанию 1)")
    args = parser.parse_args()

    if not slugify_ok(args.slug):
        sys.stderr.write("slug должен быть из латиницы, цифр, '-' или '_'.\n")
        sys.exit(1)

    dna = load_dna(args.dna)

    # дата: явный --date > captured в dna > сегодня
    captured = args.date or dna_get(dna, "captured", "date") or date.today().isoformat()

    # тип источника: эвристика
    if args.reference:
        source_type = "reference-image"
    elif args.dna:
        source_type = "dna-json"
    else:
        source_type = "unknown"

    library = args.library
    style_dir = os.path.join(library, args.slug)
    os.makedirs(os.path.join(style_dir, "reference"), exist_ok=True)
    os.makedirs(os.path.join(style_dir, "preview"), exist_ok=True)

    # 1. копируем референсы как slide-N.ext
    saved_refs = copy_references(args.reference, os.path.join(style_dir, "reference"))

    # 2. копируем dna.json
    if args.dna and os.path.isfile(args.dna):
        shutil.copy2(args.dna, os.path.join(style_dir, "dna.json"))

    # 3. копируем style.md
    if args.style_md and os.path.isfile(args.style_md):
        shutil.copy2(args.style_md, os.path.join(style_dir, "style.md"))

    # 4. meta.yaml
    meta_path = write_meta(style_dir, args.slug, dna, captured, source_type, args.version)

    # 5. INDEX.md (идемпотентно)
    index_path, replaced = upsert_index(library, args.slug, dna, source_type, captured)

    print(f"Стиль сохранён: {style_dir}")
    if saved_refs:
        print(f"  референсов скопировано: {len(saved_refs)}")
    print(f"  meta: {meta_path}")
    print(f"  INDEX: {index_path} ({'обновлена строка' if replaced else 'добавлена строка'})")


if __name__ == "__main__":
    main()
