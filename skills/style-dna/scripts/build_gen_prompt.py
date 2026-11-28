#!/usr/bin/env python3
"""build_gen_prompt.py — собирает готовый image-gen промпт из dna.json.

Берёт блок image_gen_dna (style_keywords, lighting, texture, composition,
negative), палитру (главный/акцентный цвет по ролям) и carousel_grammar
(если задан --slide-role). Всегда вшивает дисциплину воздуха:
«generous negative space, only 3-4 elements».

Только stdlib (json).

Примеры:
    python3 build_gen_prompt.py noir.json \\
        --slide-role hook --subject "founder at a desk" \\
        --headline "AI changes everything"

    python3 build_gen_prompt.py noir.json --workflow B \\
        --subject "product on table" --headline "New drop"
"""

import argparse
import json
import sys


# дисциплина воздуха — вшивается всегда, чтобы не было визуального шума
AIR_DISCIPLINE = "generous negative space, only 3-4 elements"

VALID_ROLES = ("hook", "problem", "reversal", "proof", "conclusion", "cta")
VALID_WORKFLOWS = ("A", "B", "C")


def load_dna(path):
    """Читает dna.json, при ошибке — понятное сообщение и выход."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        sys.stderr.write(f"Файл не найден: {path}\n")
        sys.exit(1)
    except json.JSONDecodeError as exc:
        sys.stderr.write(f"Битый JSON в {path}: {exc}\n")
        sys.exit(1)


def get(d, *keys, default=None):
    """Первое непустое значение по списку ключей."""
    for k in keys:
        if isinstance(d, dict) and d.get(k) not in (None, "", []):
            return d[k]
    return default


def as_list(val):
    """Приводит значение к списку строк."""
    if val is None:
        return []
    if isinstance(val, str):
        return [val]
    if isinstance(val, (list, tuple)):
        return [str(x) for x in val]
    return [str(val)]


def palette_colors_by_role(dna):
    """Возвращает (bg_hex, accent_hex) по ролям из палитры dna.

    Поддерживает палитру-список ({hex, role}) и палитру-словарь ({role: hex}).
    """
    palette = get(dna, "palette", "colors", default=[])
    bg = None
    accent = None
    if isinstance(palette, dict):
        bg = palette.get("bg") or palette.get("bg-dark") or palette.get("paper")
        accent = palette.get("accent")
    elif isinstance(palette, list):
        for item in palette:
            if not isinstance(item, dict):
                continue
            role = (item.get("role") or item.get("role_guess") or "").lower()
            h = item.get("hex")
            if not h:
                continue
            if accent is None and role == "accent":
                accent = h
            if bg is None and role in ("bg", "bg-dark", "bg-light", "paper"):
                bg = h
        # фолбэк: первый цвет как bg, самый поздний как accent
        if bg is None and palette and isinstance(palette[0], dict):
            bg = palette[0].get("hex")
    return bg, accent


def slide_from_grammar(dna, slide_role):
    """Достаёт настройки слайда из carousel_grammar по роли."""
    grammar = get(dna, "carousel_grammar", default={})
    if not isinstance(grammar, dict):
        return {}
    # роль может лежать под ключом-ролью либо в списке слайдов
    slide = grammar.get(slide_role)
    if isinstance(slide, dict):
        return slide
    slides = grammar.get("slides")
    if isinstance(slides, list):
        for s in slides:
            if isinstance(s, dict) and s.get("role") == slide_role:
                return s
    return {}


def build_prompt(dna, slide_role, workflow, subject, headline):
    """Собирает английский промпт по фиксированной редакторской структуре."""
    igd = get(dna, "image_gen_dna", "imageGenDna", default={})

    style_keywords = as_list(get(igd, "style_keywords", "styleKeywords"))
    lighting = get(igd, "lighting", default="")
    texture = get(igd, "texture", default="")
    composition = get(igd, "composition", default="")
    negative = as_list(get(igd, "negative", "negative_prompt"))
    medium = get(dna, "medium", default=get(igd, "medium", default="editorial collage"))

    bg_hex, accent_hex = palette_colors_by_role(dna)

    # настройки слайда (если задана роль)
    slide = slide_from_grammar(dna, slide_role) if slide_role else {}
    slide_bg = get(slide, "bg", default=None)
    slide_accent = get(slide, "accent", default=None)
    density = get(slide, "density", default=None)
    text_treatment = get(slide, "text_treatment", "textTreatment", default=None)

    # bg-фраза: приоритет у слайда, потом палитра
    if slide_bg:
        bg_phrase = f"Background: {slide_bg}"
    elif bg_hex:
        bg_phrase = f"Background tone {bg_hex}"
    else:
        bg_phrase = "Clean editorial background"

    # акцент: слайд > палитра
    accent = slide_accent or accent_hex
    accent_phrase = f"with {accent} accent markers" if accent else ""

    # стиль-ключи: 3-4 максимум, чтобы не размывать
    keys_phrase = ", ".join(style_keywords[:4]) if style_keywords else medium

    # сборка по структуре
    parts = []
    parts.append("Vertical editorial collage poster.")
    parts.append(bg_phrase + ".")
    parts.append(f"Main subject: {subject} in {medium} style.")
    parts.append(f"Single focal: {headline}.")
    if keys_phrase:
        parts.append(keys_phrase + ".")
    if accent_phrase:
        parts.append(accent_phrase + ".")
    # светотень и фактура — если заданы
    detail_bits = [b for b in (lighting, texture, composition) if b]
    if detail_bits:
        parts.append(", ".join(detail_bits) + ".")
    if density or text_treatment:
        dn = []
        if density:
            dn.append(f"{density} density")
        if text_treatment:
            dn.append(f"{text_treatment} text")
        parts.append(", ".join(dn) + ".")
    # дисциплина воздуха — всегда
    parts.append(f"Clean, {AIR_DISCIPLINE}.")
    parts.append(f"Style: {medium}.")

    neg = negative or ["clutter", "busy background", "low contrast"]
    parts.append("Negative: " + ", ".join(neg) + ".")

    prompt = " ".join(parts)
    # схлопываем случайные двойные пробелы
    prompt = " ".join(prompt.split())
    return prompt


def build_command(prompt, workflow):
    """Подсказка команды для generate-gpt.py (с -r для workflow B)."""
    safe = prompt.replace('"', "'")
    cmd = f'python3 generate-gpt.py -p "{safe}" -o out.png -a 3:4'
    if workflow == "B":
        cmd += " -r photo.jpg"
    return cmd


def main():
    parser = argparse.ArgumentParser(
        description="Собрать image-gen промпт из dna.json."
    )
    parser.add_argument("dna_path", help="путь к dna.json")
    parser.add_argument(
        "--slide-role", dest="slide_role", choices=VALID_ROLES,
        help="роль слайда — берёт вариацию из carousel_grammar",
    )
    parser.add_argument(
        "--workflow", choices=VALID_WORKFLOWS, default="A",
        help="A — с нуля, B — поверх фото (-r), C — гибрид",
    )
    parser.add_argument("--subject", default="central subject", help="главный субъект/персонаж")
    parser.add_argument("--headline", default="headline", help="единственный фокусный текст")
    args = parser.parse_args()

    dna = load_dna(args.dna_path)
    prompt = build_prompt(dna, args.slide_role, args.workflow, args.subject, args.headline)
    command = build_command(prompt, args.workflow)

    print("ПРОМПТ:")
    print(prompt)
    print()
    print("КОМАНДА:")
    print(command)


if __name__ == "__main__":
    main()
