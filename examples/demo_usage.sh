#!/bin/bash
# Примеры запуска notes-cli (выполнять из корня проекта)

echo "--- справка"
python main.py --help

echo "--- process: заметки с тегом python, сортировка по дате, запись в data/output.json"
python main.py -i data/notes.json --mode process --tag python

echo "--- process: поиск слова, дата, новые первыми, компактный JSON, DEBUG"
python main.py -i data/notes.json --mode process --keyword проект --after-date 2026-11-01 --newest-first --compact -v

echo "--- analyze: поиск слова через записную книжку, история операций"
python main.py -i data/notes.json --mode analyze --keyword проект

echo "--- stats: дубликаты, группировка по тегам, статистика по датам"
python main.py -i data/notes.json --mode stats --after-date 2026-11-01

echo "--- ошибка: файла нет (код выхода 1)"
python main.py -i missing.json
echo "код выхода: $?"
