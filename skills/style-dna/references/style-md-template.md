# {{name}}

`slug: {{slug}}` · извлечён {{captured}} · версия {{version}}

> {{one_liner}}

---

## Душа стиля

{{soul_paragraph}}

**Когда применять:** {{when_to_use}}

**Когда НЕ применять:** {{when_not_to_use}}

---

## Палитра

Источник: {{palette_source}} · уверенность: {{palette_confidence}}

| Роль | HEX | Доля | Где используется |
|------|-----|------|------------------|
| {{color_1_role}} | `{{color_1_hex}}` | {{color_1_pct}}% | {{color_1_note}} |
| {{color_2_role}} | `{{color_2_hex}}` | {{color_2_pct}}% | {{color_2_note}} |
| {{color_3_role}} | `{{color_3_hex}}` | {{color_3_pct}}% | {{color_3_note}} |
| {{color_n_role}} | `{{color_n_hex}}` | {{color_n_pct}}% | {{color_n_note}} |

{{palette_confidence_note}}

---

## Типографика

| Роль | Класс | Вес | Регистр | Обработка | Кандидаты | Уверенность |
|------|-------|-----|---------|-----------|-----------|-------------|
| Заголовок | {{headline_class}} | {{headline_weight}} | {{headline_case}} | {{headline_treatment}} | {{headline_candidates}} | {{headline_confidence}} |
| Текст | {{body_class}} | {{body_weight}} | {{body_case}} | {{body_treatment}} | {{body_candidates}} | {{body_confidence}} |
| Пометки | {{annotation_class}} | {{annotation_weight}} | {{annotation_case}} | {{annotation_treatment}} | {{annotation_candidates}} | {{annotation_confidence}} |

> Шрифт по растру не определяется точно — указан класс и веб-кандидаты, не конкретное семейство.

---

## Композиция и приёмы

- **Формат:** {{layout_format}}
- **Композиция:** {{layout_composition}}
- **Структура:** {{layout_structure}}
- **Выравнивание:** {{layout_alignment}}

**Плотность / воздух:** {{layout_density}} — {{density_rule}}

**Фирменные приёмы и мотивы:**

- {{device_1}}
- {{device_2}}
- {{device_n}}

---

## Грамматика карусели

Связность держит сигнатура (постоянное), живость даёт вариация (меняющееся).

**Постоянно (сигнатура):** {{constant_signature}}

**Меняется (оси вариации):** {{variable_axes}}

| № | Роль | Фон | Акцент | Плотность | Текст-приём |
|---|------|-----|--------|-----------|-------------|
| {{slide_1_n}} | {{slide_1_role}} | {{slide_1_bg}} | {{slide_1_accent}} | {{slide_1_density}} | {{slide_1_text}} |
| {{slide_2_n}} | {{slide_2_role}} | {{slide_2_bg}} | {{slide_2_accent}} | {{slide_2_density}} | {{slide_2_text}} |
| {{slide_n_n}} | {{slide_n_role}} | {{slide_n_bg}} | {{slide_n_accent}} | {{slide_n_density}} | {{slide_n_text}} |

---

## Как генерировать

### Картинки (image-gen промпт-ядро)

```
{{image_gen_core}}
```

- **Медиум:** {{medium}}
- **Свет:** {{lighting}}
- **Текстура:** {{texture}}
- **Детализация:** {{detail_level}}
- **Негатив (избегать):** {{negative}}

### Код-вёрстка (machine tokens)

- **Шкала отступов:** {{spacing_scale}} (кратно 4/8)
- **Радиусы:** {{radii}}
- **Тени:** {{shadows}}
- **Границы:** {{borders}}
- **Выделение текста:** {{text_highlight}}
- **Брейкпоинты:** {{breakpoints}}

---

## Допущения

То, что помечено низкой уверенностью или выведено догадкой — проверяй перед боевым применением:

- {{assumption_1}}
- {{assumption_2}}
- {{assumption_n}}

---

*Машинная ДНК хранится в `dna.json` рядом с этим файлом. Порядок генерации описан в `references/generation-playbook.md` скилла Style DNA.*
