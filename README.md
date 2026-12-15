# Compiler116 v1.0.0
Компилятор модельного языка, вариант 116, код 344341. Python 3.10+, Tkinter. Запуск: `python3 main.py` (Linux), `py -3.12 main.py` (Windows). Тесты: `python3 -m unittest discover -v`.

## Документация
- [api](docs/api.md)
- [control_results](docs/control_results.md)
- [data](docs/data.md)
- [grammar](docs/grammar.md)
- [gui](docs/gui.md)
- [interpreter](docs/interpreter.md)
- [language](docs/language.md)
- [lexical_grammar](docs/lexical_grammar.md)
- [poliz](docs/poliz.md)
- [productions](docs/productions.md)
- [report_map](docs/report_map.md)
- [scanner](docs/scanner.md)
- [semantics](docs/semantics.md)
- [tokens](docs/tokens.md)
- [user_guide](docs/user_guide.md)
- [wirth_guide](docs/wirth_guide.md)

[История разработки](CHANGELOG.md). Примеры: examples/control/. Схемы: docs/diagrams/. Windows и Bazzite требуют подтверждения; отчёт Word и диаграммы Вирта ещё не завершены.

## Финальный релиз
[Аудит требований и ограничения](docs/release_audit.md). [Журнал 81 теста](docs/stage10_tests.txt). Для полного GUI-теста Linux без дисплея: `xvfb-run -a python3 -m unittest discover -v`. Архив содержит исходный код, не автономный исполняемый файл.
