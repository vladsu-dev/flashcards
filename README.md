# Flashcards

[![Tests](https://github.com/vladsu-dev/flashcards/actions/workflows/tests.yml/badge.svg)](https://github.com/vladsu-dev/flashcards/actions/workflows/tests.yml)

Консольное приложение для заучивания определений. Пользователь сам создаёт карточки «термин → определение», тренируется, а программа считает ошибки и показывает самые трудные карточки.

## Возможности

- **add** — добавить карточку; проверяет, что термин и определение ещё не заняты;
- **remove** — удалить карточку по термину;
- **ask N** — задать N вопросов, выбирая карточки случайно; при ошибке показывает правильный ответ и подсказывает, если определение подходит к другому термину;
- **hardest card** — выводит карточку (или несколько) с максимальным числом ошибок;
- **reset stats** — сбрасывает статистику ошибок;
- **log** — сохраняет всю историю диалога в текстовый файл;
- **import / export** — загрузка и сохранение колоды в JSON;
- **exit** — выход; можно сразу сохранить колоду через `--export_to=cards.json`, а загрузить через `--import_from=cards.json`.

## Запуск

Нужен только Python 3.10+ (стандартная библиотека).

```bash
python flashcards.py
```

Пример сессии:

```text
Input the action (add, remove, import, export, ask, exit, log, hardest card, reset stats):
add
The card:
France
The definition of the card:
Paris
The pair ("France":"Paris") has been added.
Input the action (add, remove, import, export, ask, exit, log, hardest card, reset stats):
ask
How many times to ask?
1
Print the definition of "France":
Paris
Correct!
Input the action (add, remove, import, export, ask, exit, log, hardest card, reset stats):
exit
Bye bye!
```

Загрузка сохранённой колоды:

```bash
python flashcards.py --import_from=cards.json --export_to=cards.json
```

Формат файла — JSON: `{"France": {"definition": "Paris", "mistakes": 0}}`.

## Как устроено

- `cards` — словарь карточек, `log_lines` — журнал всех выведенных и введённых строк;
- действия разбиты на функции `action_add`, `action_ask`, `action_import` и т. д.;
- ввод-вывод идёт через небольшие обёртки `read()` / `out()`, поэтому каждое сообщение попадает в лог;
- `save_cards()` / `load_cards()` сериализуют колоду в JSON в UTF-8.

```text
flashcards/
├── flashcards.py
├── tests/test_flashcards.py
└── README.md
```

## Тесты

```bash
python -m unittest discover -s tests -v
```

Тесты запускают приложение в подпроцессе и проверяют сценарии: добавление и удаление карточек, правильный и неправильный ответ, подсчёт трудных карточек, сброс статистики, экспорт/импорт JSON и сохранение лога.

## Чему научился

- работать со словарями, списками и JSON;
- проектировать интерактивный цикл с командами;
- выбирать случайные элементы и считать статистику ошибок;
- тестировать консольное приложение через подпроцесс.

Проект выполнен в рамках курса **Python Developer** на [Hyperskill](https://hyperskill.org/).

## Лицензия

[MIT](LICENSE) © 2026 Vladislav Subarev.
