#!/usr/bin/env python3
"""list_styles.py — печатает аккуратный список стилей из библиотеки.

Сначала пытается прочитать <library>/INDEX.md; если его нет — сканит
папки <library>/*/meta.yaml. Выводит slug, name, палитру-чипсы (hex),
дату, confidence. Если библиотека пуста — дружелюбное сообщение.

Только stdlib (os, re).

Примеры:
    python3 list_styles.py
    python3 list_styles.py --library ./design-library
"""

import argparse
import os
import re
import sys


def parse_index(index_path):
    """Парсит markdown-таблицу INDEX.md в список dict-ов."""
    rows = []
    with open(index_path, "r", encoding="utf-8") as fh:
        lines = fh.readlines()

    header_seen = False
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        # шапка таблицы
        if not header_seen and "slug" in [c.lower() for c in cells]:
            header_seen = True
            continue
        # разделитель | --- | --- |
        if set("".join(cells)) <= set("-: "):
            continue
        if len(cells) < 6:
            continue
        rows.append({
            "slug": cells[0],
            "name": cells[1],
            "palette": cells[2],
            "source": cells[3],
            "date": cells[4],
            "confidence": cells[5],
        })
    return rows


def parse_meta_yaml(path):
    """Простейший парсер плоского meta.yaml (key: value)."""
    data = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            if ":" in line:
                k, _, v = line.partition(":")
                data[k.strip()] = v.strip()
    return data


def scan_metas(library):
    """Собирает стили, сканируя <library>/*/meta.yaml."""
    rows = []
    if not os.path.isdir(library):
        return rows
    for name in sorted(os.listdir(library)):
        meta = os.path.join(library, name, "meta.yaml")
        if os.path.isfile(meta):
            d = parse_meta_yaml(meta)
            rows.append({
                "slug": d.get("slug", name),
                "name": d.get("name", "—"),
                "palette": "—",  # в meta.yaml палитры нет — покажем прочерк
                "source": d.get("source_type", "—"),
                "date": d.get("captured", "—"),
                "confidence": d.get("confidence", "—"),
            })
    return rows


def palette_chips(palette_str):
    """Выделяет hex-цвета из строки палитры для показа чипсами."""
    hexes = re.findall(r"#[0-9a-fA-F]{3,8}", palette_str or "")
    if not hexes:
        return palette_str or "—"
    return " ".join(hexes)


def print_styles(rows):
    """Печатает аккуратную таблицу стилей."""
    print(f"Стилей в библиотеке: {len(rows)}")
    print("═" * 60)
    for r in rows:
        print(f"  {r['slug']}  —  {r['name']}")
        print(f"     палитра: {palette_chips(r['palette'])}")
        print(f"     дата: {r['date']}   confidence: {r['confidence']}   "
              f"источник: {r['source']}")
        print("─" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Показать список стилей из библиотеки дизайна."
    )
    parser.add_argument("--library", default="./design-library", help="папка библиотеки")
    args = parser.parse_args()

    library = args.library
    index_path = os.path.join(library, "INDEX.md")

    rows = []
    if os.path.isfile(index_path):
        rows = parse_index(index_path)
    # если INDEX пуст или его нет — пробуем по meta.yaml
    if not rows:
        rows = scan_metas(library)

    if not rows:
        print(f"Библиотека пуста ({library}).")
        print("Добавь первый стиль: python3 save_style.py --slug <name> "
              "--reference <img> --dna <dna.json>")
        return

    print_styles(rows)


if __name__ == "__main__":
    main()
