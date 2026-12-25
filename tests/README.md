# Тесты PC CLUB

В этой папке находятся автоматические тесты проекта.

## Что проверяется сейчас

Файл `test_auth.py` проверяет:

- что страница `/login` открывается успешно;
- что POST-запрос `/logout` возвращает редирект на `/login`.

Тесты используют временную SQLite-базу. Реальная удалённая PostgreSQL при запуске тестов не изменяется и не требуется для этих проверок.

## Как запустить

Из корневой папки проекта выполни в PowerShell:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run-tests.ps1
```

Скрипт `run-tests.ps1` ищет доступный Python. Если основной Python из `venv` отсутствует, он использует доступную резервную установку и подключает зависимости из `venv\Lib\site-packages`.

Альтернативный запуск через Python:

```powershell
python run_tests.py
```

Успешный запуск заканчивается строками:

```text
Ran 2 tests
OK
```

## Структура

```text
tests/
├── README.md
└── test_auth.py

run_tests.py      # запуск тестов через Python
run-tests.ps1     # удобный запуск из PowerShell
```
