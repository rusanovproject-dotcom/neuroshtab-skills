# Решала для Codex

Позовите Решалу, когда знаете, что хочется изменить, но пока непонятно, в чём причина и с чего начать. Он проверит факты, подключит нужные методы, сделает первый вариант решения и покажет, как его проверил.

## Установка одним сообщением

Откройте папку своего проекта в Codex и отправьте сообщение целиком.

```text
Установи Решалу в текущий проект. Покажи состав, запусти install.py со всеми зависимостями, сохрани мои версии и проверь через --check. Инструкция на https://github.com/rusanovproject-dotcom/neuroshtab-skills/tree/main/skills/reshala
```

Установка занимает одну команду в терминале из корня проекта на macOS или Linux. Нужны Python 3.9+, curl и доступ к GitHub. Можно заранее [посмотреть установщик](install.py).

```bash
curl -fsSL https://raw.githubusercontent.com/rusanovproject-dotcom/neuroshtab-skills/main/skills/reshala/install.py | python3 -
```

В Windows можно отправить то же сообщение в Codex или [скачать install.py](https://github.com/rusanovproject-dotcom/neuroshtab-skills/raw/refs/heads/main/skills/reshala/install.py) в Загрузки и выполнить из проекта в PowerShell.

```powershell
py -3 "$HOME\Downloads\install.py"
```

Установщик сначала покажет список, версии и каталог назначения. Затем получит нужные файлы, сверит контрольные суммы и выведет итог. На чистом проекте ожидайте **15/15**. Откройте новый чат в этой же папке.

## Первый запуск

Попробуйте на встроенном вымышленном примере. Собственные файлы для этого не нужны.

```text
$reshala Разбери учебную воронку. Какую проблему ты нашёл? Покажи готовое решение, как ты его проверил и почему выбрал эти скиллы.
```

Затем на своём проекте.

```text
Позови Решалу. У меня каша с воронкой. После вебинара люди спрашивают про продукт и пропадают. Вот мои материалы. Помоги понять, что происходит, предложи первую правку и проверь её. Ничего не отправляй.
```

Можно начать с «У меня проблема» или «Мне нужно решить». Для явного вызова в Codex используйте `$reshala`. В обычном тексте Решала также понимает `/reshala`. Отдельная системная команда меню не создаётся.

## Что устанавливается

В папке проекта `.agents/skills/` появятся два навыка НейроШтаба и 13 навыков авторов. Нажмите на название, чтобы открыть именно ту версию, которая используется при установке.

| Источник | Скиллы | Задача |
|---|---|---|
| [НейроШтаб](https://github.com/rusanovproject-dotcom/neuroshtab-skills) | [reshala](SKILL.md), [reshala-root-cause-analysis](../reshala-root-cause-analysis/SKILL.md) | Выбрать маршрут и проверить причины |
| [mattpocock/skills](https://github.com/mattpocock/skills) | [grilling](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/skills/productivity/grilling/SKILL.md), [prototype](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/skills/engineering/prototype/SKILL.md), [research](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/skills/engineering/research/SKILL.md), [wayfinder](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/skills/engineering/wayfinder/SKILL.md) | Разобраться в задаче и показать прототип |
| [obra/superpowers](https://github.com/obra/superpowers) | [brainstorming](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/SKILL.md), [verification-before-completion](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md) | Найти альтернативы и проверить результат |
| [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | [opportunity-solution-tree](https://github.com/phuryn/pm-skills/blob/9af7bfd0bc47fdad43c2eaa7a43cd13918e7aaef/pm-product-discovery/skills/opportunity-solution-tree/SKILL.md), [pre-mortem](https://github.com/phuryn/pm-skills/blob/9af7bfd0bc47fdad43c2eaa7a43cd13918e7aaef/pm-execution/skills/pre-mortem/SKILL.md), [prioritize-assumptions](https://github.com/phuryn/pm-skills/blob/9af7bfd0bc47fdad43c2eaa7a43cd13918e7aaef/pm-product-discovery/skills/prioritize-assumptions/SKILL.md), [strategy-red-team](https://github.com/phuryn/pm-skills/blob/9af7bfd0bc47fdad43c2eaa7a43cd13918e7aaef/pm-execution/skills/strategy-red-team/SKILL.md) | Сопоставить решения, проверить предположения и смоделировать провал |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | [analytics](https://github.com/coreyhaines31/marketingskills/blob/913b9028f33948979784d5fe012f604d42eb9b7c/skills/analytics/SKILL.md), [emails](https://github.com/coreyhaines31/marketingskills/blob/913b9028f33948979784d5fe012f604d42eb9b7c/skills/emails/SKILL.md), [free-tools](https://github.com/coreyhaines31/marketingskills/blob/913b9028f33948979784d5fe012f604d42eb9b7c/skills/free-tools/SKILL.md) | Проверить цифры, подготовить письма или полезный инструмент |

Каждый внешний навык получает своё исходное имя и оригинальный `SKILL.md` со всеми файлами его каталога и лицензией. Для новых зависимостей в `agents/openai.yaml` устанавливается явный вызов. Это позволяет использовать их по отдельности через `$`, например `$pre-mortem`. Во время разбора Решала открывает только нужную [карточку метода](references) и локальный оригинал. Отдельного агента он может позвать, если среда и поручение допускают делегирование. Поиск в сети требует доступа к сети.

## Как работает установка

- [Список зависимостей](dependencies.json) фиксирует ревизии четырёх репозиториев и SHA-256 файлов. Установщик получает архивы с GitHub, сохраняет только выбранные навыки и лицензии. Никакие скрипты из этих архивов при установке не запускаются.
- Установка действует в текущем проекте. Глобальные навыки не изменяются. Архивы репозиториев обрабатываются в памяти. Содержимое проекта не отправляется.
- При повторном запуске совпадающие папки пропускаются. Если навык автора уже установлен в проекте под тем же именем, существующая версия остаётся. Статус «своя версия» означает, что её совместимость с Решалой нужно проверить отдельно.
- Для стандартного Решалы из ZIP 1.0 старая папка сохраняется в `.agents/reshala-backup-…/reshala`. Старые модули с префиксом `reshala-` остаются на месте. В счётчике учитываются только 15 навыков текущего комплекта.
- Если установщик находит конфликт имён, ссылку вместо папки или изменённый файл своей установки, посмотрите указанный путь, сохраните собственную версию отдельно и повторите установку. При сетевой ошибке запустите команду ещё раз. Все исходники скачиваются и проверяются до размещения навыков.

## Для Codex и ручной проверки

Скачайте [install.py](https://raw.githubusercontent.com/rusanovproject-dotcom/neuroshtab-skills/main/skills/reshala/install.py) во временную папку и просмотрите его. Рабочая директория при запуске — корень проекта пользователя. Сначала запустите файл с `--plan` и покажите пользователю состав и источники. Если поручена установка, продолжайте в том же запросе без дополнительного подтверждения. Запустите этот же файл без флагов, после успеха выполните проверку. Для предварительного просмотра без установки достаточно `--plan`. Если доступна локальная копия всего репозитория, можно использовать её установщик. Не ограничивайтесь копированием папки Решалы, для полного маршрута нужны соседние навыки.

Проверка после установки из корня проекта работает локально.

```bash
python3 .agents/skills/reshala/install.py --check
```

Проверка подтверждает наличие файлов и целостность управляемых копий. Для проверки поведения откройте новый чат и запустите учебный пример выше.
