# Итоговый проект: notes-cli - Система управления заметками

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»

---

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `notes-cli` - Система управления заметками |
| Предметная область | Система управления заметками |
| Автор | Семериков Иван |
| Группа | ИТ-1 |
| Репозиторий | https://github.com/chxsley/notes-cli |
| Дата сдачи | 23.12.2026 |
| Версия | 1.0.0 |

---

## 2. Описание предметной области

### 2.1. Что делает проект

Консольное приложение для поиска, фильтрации и анализа заметок. Пользователь
хранит заметки в JSON-файле и может искать их по тегам, ключевым словам и датам
создания, сортировать по дате и получать статистику: дубликаты по названию,
группировку по тегам и сводку по датам. Утилита рассчитана на тех, кто ведёт
много заметок и хочет быстро находить нужные.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| `title` | `str` | название заметки |
| `content` | `str` | текст заметки |
| `tags` | `list[str]` | список тегов |
| `created_at` | `str` | дата создания в формате `ГГГГ-ММ-ДД` |

Формат входного файла: `.json`

Обоснование выбора формата: заметка представляет собой запись с несколькими
разнотипными полями (строки, список тегов), поэтому выбран формат JSON: он
хорошо хранит вложенные структуры и читается человеком.

### 2.3. Пример входных данных

```json
[
  {"title": "Идеи для проекта", "content": "Сделать CLI-утилиту для анализа данных",
   "tags": ["работа", "python"], "created_at": "2026-10-15"},
  {"title": "Список книг", "content": "Прочитать Чистый код и Рефакторинг",
   "tags": ["учёба", "книги"], "created_at": "2026-11-01"},
  {"title": "Рецепт", "content": "Паста карбонара: спагетти, бекон, яйца, сыр",
   "tags": ["дом", "кулинария"], "created_at": "2026-11-20"}
]
```

---

## 3. Архитектура проекта

### 3.1. Структура каталогов

```
notes-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── .coveragerc
├── main.py
├── data/
│   ├── notes.json
│   ├── output.json
│   └── app.log
├── src/
│   └── notes_cli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   ├── note_book.py
│       │   └── stats.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   ├── test_pipeline.py
│   ├── test_edge_cases.py
│   └── test_cli.py
├── profiling/
│   └── profile_project.py
└── examples/
    └── demo_usage.sh
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для фильтрации, поиска и сортировки заметок | ЛР 8 |
| `decorators/` | Декораторы логирования, подсчёта вызовов и замера времени | ЛР 8 |
| `analyzers/note_book.py` | Класс `NoteBook` с магическими методами и класс-методами | ЛР 7, 9 |
| `analyzers/stats.py` | Функции: дубликаты, группировка по тегам, статистика по датам | ЛР 2, 8 |
| `pipeline/` | Класс-конвейер последовательной обработки | ЛР 8 |
| `logger.py` | Настройка логирования (консоль и файл) | ЛР 11 |
| `main.py` | CLI-интерфейс, обработка ошибок, коды выхода | ЛР 10 |
| `tests/` | Юнит-тесты | ЛР 12 |
| `profiling/` | Скрипт профилирования | ЛР 11 |

### 3.3. Реализованные компоненты

Фабрики-замыкания:
- `create_tag_filter(tag)` - оставляет заметки с заданным тегом
- `create_date_filter(after_date)` - оставляет заметки, созданные начиная с даты (включительно)
- `create_keyword_search(keyword)` - ищет слово в названии и тексте без учёта регистра
- `create_date_sorter(reverse)` - сортирует заметки по дате создания
- `create_pipeline(filters)` - конвейерная фабрика

Декораторы:
- `@log_calls` - логирование вызовов (применён к `NoteBook.from_json`)
- `@count_calls` - подсчёт вызовов (применён к `NotePipeline.process`)
- `@measure_time` - собственный декоратор: пишет в лог время работы функции
  (применён к `NotePipeline.process` и `date_stats`)

**Класс-методы:**
- `NoteBook.from_json(path)` - создаёт записную книжку из JSON-файла
- `NoteBook.from_notes_list(notes)` - создаёт записную книжку из списка заметок
  (с проверкой формата)

Магические методы:
- `__len__`, `__str__`, `__call__`, `__iter__`

Функции анализа: `find_duplicates` (дубликаты по названию), `group_by_tag`
(группировка по тегам), `date_stats` (статистика по датам).

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | путь к входному файлу |
| `--output` | `-o` | `str` | путь к выходному файлу |
| `--mode` | `-m` | `str` | режим работы (`process`/`analyze`/`stats`) |
| `--verbose` | `-v` | флаг | подробный вывод (DEBUG в консоли) |
| `--tag` | - | `str` | оставить заметки с этим тегом |
| `--keyword` | - | `str` | оставить заметки со словом в названии или тексте |
| `--after-date` | - | дата `ГГГГ-ММ-ДД` | оставить заметки, созданные начиная с даты |
| `--newest-first` | - | флаг | сортировка от новых к старым |
| `--compact` | - | флаг | запись JSON без отступов (оптимизация записи) |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 36 |
| Пройдено | 36 |
| Провалено | 0 |
| Покрытие кода | 98% |

### 4.2. Вывод запуска тестов

Команда: `python -m unittest discover tests -v`

```
test_call_applies_operation_and_updates_history (test_analyzers.TestNoteBook.test_call_applies_operation_and_updates_history) ... ok
test_date_stats (test_analyzers.TestNoteBook.test_date_stats) ... ok
test_find_duplicates_ignores_case_and_spaces (test_analyzers.TestNoteBook.test_find_duplicates_ignores_case_and_spaces) ... ok
test_from_notes_list_uses_cls (test_analyzers.TestNoteBook.test_from_notes_list_uses_cls) ... ok
test_group_by_tag (test_analyzers.TestNoteBook.test_group_by_tag) ... ok
test_save_and_from_json_roundtrip (test_analyzers.TestNoteBook.test_save_and_from_json_roundtrip) ... ok
test_str_shows_first_three_titles (test_analyzers.TestNoteBook.test_str_shows_first_three_titles) ... ok
test_after_date_argument_filters_notes (test_cli.TestCli.test_after_date_argument_filters_notes) ... ok
test_analyze_and_stats_modes_print_result (test_cli.TestCli.test_analyze_and_stats_modes_print_result) ... ok
test_broken_json_and_wrong_format_return_code_3 (test_cli.TestCli.test_broken_json_and_wrong_format_return_code_3) ... ok
test_compact_flag_writes_json_without_indent (test_cli.TestCli.test_compact_flag_writes_json_without_indent) ... ok
test_missing_file_returns_code_1 (test_cli.TestCli.test_missing_file_returns_code_1) ... ok
test_output_in_unwritable_place_returns_code_2 (test_cli.TestCli.test_output_in_unwritable_place_returns_code_2) ... ok
test_process_mode_filters_and_sorts_by_date (test_cli.TestCli.test_process_mode_filters_and_sorts_by_date) ... ok
test_stats_mode_on_empty_result (test_cli.TestCli.test_stats_mode_on_empty_result) ... ok
test_verbose_flag_switches_debug_output (test_cli.TestCli.test_verbose_flag_switches_debug_output) ... ok
test_wrong_date_argument_stops_with_argparse_error (test_cli.TestCli.test_wrong_date_argument_stops_with_argparse_error) ... ok
test_count_calls_is_independent_for_each_function (test_decorators.TestDecorators.test_count_calls_is_independent_for_each_function) ... ok
test_decorators_keep_name_and_docstring (test_decorators.TestDecorators.test_decorators_keep_name_and_docstring) ... ok
test_log_calls_returns_result_and_writes_log (test_decorators.TestDecorators.test_log_calls_returns_result_and_writes_log) ... ok
test_measure_time_returns_result_and_logs_time (test_decorators.TestDecorators.test_measure_time_returns_result_and_logs_time) ... ok
test_broken_json_raises_value_error (test_edge_cases.TestEdgeCases.test_broken_json_raises_value_error) ... ok
test_empty_file_gives_empty_book_with_warning (test_edge_cases.TestEdgeCases.test_empty_file_gives_empty_book_with_warning) ... ok
test_empty_input_gives_empty_result (test_edge_cases.TestEdgeCases.test_empty_input_gives_empty_result) ... ok
test_invalid_format_raises_value_error (test_edge_cases.TestEdgeCases.test_invalid_format_raises_value_error) ... ok
test_missing_file_and_folder_raise_errors (test_edge_cases.TestEdgeCases.test_missing_file_and_folder_raise_errors) ... ok
test_no_note_passes_or_all_notes_pass (test_edge_cases.TestEdgeCases.test_no_note_passes_or_all_notes_pass) ... ok
test_note_without_keys_does_not_raise_key_error (test_edge_cases.TestEdgeCases.test_note_without_keys_does_not_raise_key_error) ... ok
test_closures_are_independent (test_factories.TestFactories.test_closures_are_independent) ... ok
test_date_filter_includes_boundary_date (test_factories.TestFactories.test_date_filter_includes_boundary_date) ... ok
test_date_sorter_sorts_in_both_directions (test_factories.TestFactories.test_date_sorter_sorts_in_both_directions) ... ok
test_keyword_search_ignores_case (test_factories.TestFactories.test_keyword_search_ignores_case) ... ok
test_pipeline_applies_operations_left_to_right (test_factories.TestFactories.test_pipeline_applies_operations_left_to_right) ... ok
test_tag_filter_keeps_only_tagged_notes (test_factories.TestFactories.test_tag_filter_keeps_only_tagged_notes) ... ok
test_len_and_iter_return_operations (test_pipeline.TestPipeline.test_len_and_iter_return_operations) ... ok
test_process_applies_operations_and_returns_result (test_pipeline.TestPipeline.test_process_applies_operations_and_returns_result) ... ok

----------------------------------------------------------------------
Ran 36 tests

OK
```

### 4.3. Отчёт о покрытии кода

Команды:

```
coverage run -m unittest discover tests
coverage report
```

```
Name                                      Stmts   Miss  Cover   Missing
-----------------------------------------------------------------------
main.py                                     133      8    94%   147, 174, 211, 213, 216-217, 225, 238
src\notes_cli\__init__.py                     6      0   100%
src\notes_cli\analyzers\__init__.py           3      0   100%
src\notes_cli\analyzers\note_book.py         81      0   100%
src\notes_cli\analyzers\stats.py             44      0   100%
src\notes_cli\decorators\__init__.py          2      0   100%
src\notes_cli\decorators\tools.py            29      0   100%
src\notes_cli\factories\__init__.py           2      0   100%
src\notes_cli\factories\transformers.py      46      0   100%
src\notes_cli\logger.py                      20      0   100%
src\notes_cli\pipeline\__init__.py            2      0   100%
src\notes_cli\pipeline\processor.py          21      0   100%
-----------------------------------------------------------------------
TOTAL                                       389      8    98%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| Фабрики | 6 | фильтры, поиск без учёта регистра, граница даты, сортировка в обе стороны, порядок в конвейере, независимость замыканий |
| Декораторы | 4 | подсчёт вызовов, запись в лог, метаданные (`wraps`), время работы |
| Класс-анализатор и статистика | 7 | `__call__` и история, `__str__`, класс-методы с `cls`, сохранение и чтение файла, дубликаты, группировка, статистика по датам |
| Конвейер | 2 | последовательное применение, `__len__` и `__iter__` |
| Граничные случаи | 7 | пустой ввод, заметка без ключей, фильтр без совпадений, неверный формат и даты, битый JSON, несуществующий файл и папка, пустой файл |
| Командная строка | 10 | режимы, коды выхода 1, 2 и 3, `--after-date`, `--newest-first`, `--compact`, флаг `-v`, неверная дата |

---

## 5. Результаты профилирования

Профилировался проект на 20 000 случайных заметок (данные создаёт
`profiling/profile_project.py`, после запуска он их удаляет). Окружение:
Python 3.12, Linux. Значения зависят от компьютера. Запуск:
`python profiling/profile_project.py`.

Профилирование выполнялось дважды: до и после оптимизации (описана в 5.4).

### 5.1. Профилирование через `cProfile`

Команда запуска:
```
python -m cProfile -s cumulative main.py -i data/notes.json --mode process
```
В скрипте профилируется полный запуск `main.main()` в режиме `process`
(`--tag python --keyword проект --after-date 2026-03-01 --newest-first`).

**До оптимизации:** всего 0.371 сек, 1 135 713 вызовов функций.
Топ-5 функций по собственному времени:

| Функция | Вызовов | Общее время (сек) |
|---|:---:|:---:|
| `_strptime.py:_strptime` | 20 001 | 0.087 |
| `note_book.py:validate_notes` | 1 | 0.033 |
| `dict.get` | 179 009 | 0.023 |
| `encoder.py:_iterencode_list` | 97 705 | 0.022 |
| `decoder.py:raw_decode` | 1 | 0.021 |

**После оптимизации:** всего 0.185 сек, 715 713 вызовов функций.

| Функция | Вызовов | Общее время (сек) |
|---|:---:|:---:|
| `note_book.py:validate_notes` | 1 | 0.026 |
| `decoder.py:raw_decode` | 1 | 0.022 |
| `encoder.py:_iterencode_list` | 97 705 | 0.021 |
| `encoder.py:_iterencode_dict` | 79 559 | 0.019 |
| `isinstance` | 203 259 | 0.014 |

### 5.2. Профилирование через `timeit`

1000 вызовов на наборе из 10 заметок (`data/notes.json`). Значения в двух
колонках совпадают числом, потому что 1000 вызовов за X секунд - это X
миллисекунд на один вызов.

| Функция | 1000 вызовов (сек) | Один вызов (мс) |
|---|:---:|:---:|
| `create_tag_filter` | 0.0010 | 0.0010 |
| `create_keyword_search` | 0.0036 | 0.0036 |
| `create_date_filter` | 0.0009 | 0.0009 |
| `create_date_sorter` | 0.0009 | 0.0009 |
| `create_pipeline` (4 операции) | 0.0021 | 0.0021 |
| `find_duplicates` | 0.0022 | 0.0022 |
| `group_by_tag` | 0.0015 | 0.0015 |
| `date_stats` | 0.0100 (до оптимизации 0.0190) | 0.0100 |

### 5.3. Сравнение режимов работы

Полный запуск `main.py` отдельным процессом, 20 000 заметок, минимум из
3 запусков:

| Режим | До оптимизации (сек) | После (сек) |
|---|:---:|:---:|
| `process` (фильтры, сортировка, запись с отступами) | 0.159 | 0.101 |
| `process --compact` (запись без отступов) | 0.149 | 0.091 |
| `process` без фильтров (запись всех заметок) | 0.235 | 0.174 |
| `process --compact` без фильтров | 0.188 | 0.122 |
| `analyze` | 0.161 | 0.102 |
| `stats` | 0.159 | 0.097 |
| для сравнения: `stats` на 10 заметках (запуск Python и импорты) | 0.037 | 0.035 |

### 5.4. Узкое место и рекомендация по оптимизации

**Найденное узкое место:** функция `validate_notes` (проверка формата данных
при загрузке) занимала 0.239 из 0.371 сек, то есть 64% всего времени, причём
0.187 сек из них тратилось на 20 001 вызов `datetime.strptime` для проверки
дат. `strptime` разбирает формат на чистом Python и медленный. Из-за этого все
режимы (`process`, `analyze`, `stats`) работали почти одинаково долго: загрузка
файла была дороже самой обработки.

**Сделано:** проверка даты заменена на `is_valid_date`: сначала проверяется
положение дефисов, затем вызывается `date.fromisoformat` (реализован на C).
Результат: `validate_notes` стала быстрее в 4.5 раза (0.239 -> 0.053 сек), весь
запуск `process` ускорился с 0.371 до 0.185 сек (в 2 раза), а режимы
`process`, `analyze`, `stats` стали быстрее на 36-39% (например, `stats`
0.159 -> 0.097 сек).

**Вторая оптимизация (запись результата):** добавлен аргумент `--compact` и
параметр `NoteBook.save(path, compact=True)`. Параметр `indent=2` отключает
быстрый кодировщик на C, и `json.dumps` работает на чистом Python. Запись
20 000 заметок без отступов занимает 0.033 сек вместо 0.081 сек (в 2.4 раза
быстрее), а запуск `process` без фильтров ускоряется с 0.174 до 0.122 сек
(на 30%).

**Рекомендации по дальнейшей оптимизации:**

1. Оставшиеся 29% времени (`validate_notes`, 0.053 из 0.185 сек) можно
   сократить, кэшируя проверку даты через `functools.lru_cache`: в реальных
   данных даты часто повторяются.
2. Для больших файлов всегда использовать `--compact`; отступы нужны только
   небольшим файлам, которые читает человек.
3. `create_keyword_search` в 3-4 раза медленнее остальных фильтров, потому что
   приводит название и текст каждой заметки к нижнему регистру при каждом
   вызове. Можно один раз сохранять версию в нижнем регистре.

---

## 6. Выводы

### 6.1. Что удалось

- Реализованы 4 фабрики-замыкания и `create_pipeline`, 3 декоратора (один
  собственный `@measure_time`), класс `NoteBook` с 2 класс-методами и
  магическими методами `__len__`, `__str__`, `__call__`, `__iter__`,
  класс-конвейер `NotePipeline`.
- Полноценный CLI с 3 режимами, 5 специфичными аргументами, обработкой ошибок
  с кодами выхода 0-3 и логированием с уровнями DEBUG, INFO, WARNING, ERROR
  в консоль и файл.
- 36 юнит-тестов (все проходят) с проверкой граничных случаев и командной
  строки.
- Профилирование нашло реальное узкое место (проверка дат), оптимизация
  ускорила работу утилиты в 2 раза.

### 6.2. Что не удалось / возникшие трудности

- Часть ветвей обработки ошибок (например, «нет прав на чтение файла») зависит
  от прав доступа в операционной системе и не воспроизводится в тестах.
- Пакет лежит в папке `src/`, поэтому для импорта из консоли нужно добавлять
  `src` в пути поиска модулей (`PYTHONPATH=src`); `main.py` и тесты делают это
  сами.

### 6.3. Что можно улучшить в будущем

- Добавить команды создания и удаления заметок и поддержку формата CSV.
- Сравнивать теги без учёта регистра и искать по нескольким тегам сразу.
- Оформить пакет для установки через `pip` и настроить CI на GitHub Actions.

---

## Приложение А. Примеры запуска

```
python main.py -i data/notes.json --mode process --tag python
python main.py -i data/notes.json --mode analyze --keyword проект
python main.py -i data/notes.json --mode stats --after-date 2026-11-01
python main.py -i data/notes.json --mode process -v --newest-first --compact
python main.py -i data/missing.json
```

## Приложение Б. Пример содержимого `data/app.log`

```
[2026-12-22 01:21:22] [INFO] Запуск notes-cli v1.0.0
[2026-12-22 01:21:22] [INFO] Загружено заметок: 10
[2026-12-22 01:21:22] [DEBUG] Добавлен в конвейер: тег 'python'
[2026-12-22 01:21:22] [DEBUG] Исходных заметок: 10
[2026-12-22 01:21:22] [DEBUG] Шаг 1 - тег 'python': заметок 3
[2026-12-22 01:21:22] [DEBUG] Шаг 2 - сортировка по дате (старые первыми): заметок 3
[2026-12-22 01:21:22] [DEBUG] 'process' выполнена за 0.000045 сек
[2026-12-22 01:21:22] [INFO] Конвейер выполнен: было 10, стало 3
[2026-12-22 01:21:22] [INFO] Результат сохранён: data/output.json (3 заметок)
[2026-12-22 01:21:22] [ERROR] файл не найден: data/missing.json
```

## Приложение В. История коммитов

```
* 519d8ba (HEAD -> main) docs: add README, REPORT and demo script
*   9fd5c06 merge: feature/profiling into main
|\
| * b6d8303 (feature/profiling) feat: add profiling script with cProfile, timeit and mode comparison
|/
*   d1a1f51 merge: feature/tests into main
|\
| * 0850917 (feature/tests) test: add tests for NoteBook, pipeline, edge cases and CLI
| * c81b1fd test: add unit tests for factories and decorators
|/
*   c184b84 merge: feature/cli into main
|\
| * 82e3f01 (feature/cli) feat: add CLI with argparse, file handling and exit codes
| * ed8bb77 feat: add logging setup with console and file handlers
| * 68490df chore: add sample notes data
|/
*   16fbeaa merge: feature/core into main
|\
| * c844060 (feature/core) feat: add global init
| * 13641e3 feat: add NoteBook with classmethods, statistics functions and NotePipeline
| * 7fb21d7 feat: add decorators log_calls, count_calls and measure_time
| * 9d543ae feat: add closure factories for filtering, searching and sorting notes
|/
* 04856c0 chore: initialize project with gitignore, license and requirements
```

---

*Отчёт подготовлен в рамках итогового проекта курса «Программирование на Python».*
