# Спецификация процедур
Параметры извлечены из исходного кода v0.8.0. Для ключевых процедур назначение и результат указаны явно; вспомогательные процедуры перечислены для навигации.

## compiler/__init__.py
| Процедура | Параметры | Назначение |
|---|---|---|

## compiler/derivation.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `N` | `s` | Служебная процедура N; см. реализацию в указанном модуле. |
| `rule` | `lhs, *alternatives` | Служебная процедура rule; см. реализацию в указанном модуле. |
| `production_text` | `i` | Служебная процедура production_text; см. реализацию в указанном модуле. |
| `nt` | `name, *children` | Служебная процедура nt; см. реализацию в указанном модуле. |
| `convert` | `node` | Служебная процедура convert; см. реализацию в указанном модуле. |
| `derive` | `tree` | Формирует левосторонний вывод |
| `tree_text` | `tree` | Формирует текст дерева |
| `export_text` | `tree` | Экспорт дерева и вывода |

## compiler/interpreter.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `display` | `v` | Служебная процедура display; см. реализацию в указанном модуле. |
| `Interpreter.__init__` | `self, program, inputs=(), max_steps=10000` | Служебная процедура __init__; см. реализацию в указанном модуле. |
| `Interpreter.pop` | `self` | Служебная процедура pop; см. реализацию в указанном модуле. |
| `Interpreter.symbol` | `self, i` | Служебная процедура symbol; см. реализацию в указанном модуле. |
| `Interpreter.store` | `self, a, v` | Проверяет тип и записывает значение |
| `Interpreter.read` | `self, a` | Читает очередное входное значение |
| `Interpreter.jump` | `self, label` | Проверяет метку и меняет PC |
| `Interpreter.step` | `self` | Выполняет одну команду, возвращает Step или None |
| `Interpreter.run` | `self` | Выполняет до остановки |
| `Interpreter.export` | `self` | Формирует текстовое представление |

## compiler/lexer.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `Lexer.scan` | `self, source` | Нормализует строки, формирует токены и таблицы |

## compiler/parser.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `Parser.parse` | `self, tokens` | Проверяет полную программу и возвращает Node |
| `Parser.peek` | `self` | Служебная процедура peek; см. реализацию в указанном модуле. |
| `Parser.skip_lines` | `self` | Служебная процедура skip_lines; см. реализацию в указанном модуле. |
| `Parser.look` | `self, offset=0` | Служебная процедура look; см. реализацию в указанном модуле. |
| `Parser.at` | `self, *words` | Служебная процедура at; см. реализацию в указанном модуле. |
| `Parser.fail` | `self, expected` | Служебная процедура fail; см. реализацию в указанном модуле. |
| `Parser.take` | `self, *words, table=None, lines=True` | Служебная процедура take; см. реализацию в указанном модуле. |
| `Parser.identifier` | `self` | Служебная процедура identifier; см. реализацию в указанном модуле. |
| `Parser.program` | `self` | Служебная процедура program; см. реализацию в указанном модуле. |
| `Parser.item` | `self` | Служебная процедура item; см. реализацию в указанном модуле. |
| `Parser.declaration` | `self` | Служебная процедура declaration; см. реализацию в указанном модуле. |
| `Parser.statement` | `self` | Обрабатывает оператор согласно уровню анализа |
| `Parser.compound` | `self` | Служебная процедура compound; см. реализацию в указанном модуле. |
| `Parser.assignment` | `self` | Служебная процедура assignment; см. реализацию в указанном модуле. |
| `Parser.conditional` | `self` | Служебная процедура conditional; см. реализацию в указанном модуле. |
| `Parser.fixed` | `self` | Служебная процедура fixed; см. реализацию в указанном модуле. |
| `Parser.loop` | `self` | Служебная процедура loop; см. реализацию в указанном модуле. |
| `Parser.input_stmt` | `self` | Служебная процедура input_stmt; см. реализацию в указанном модуле. |
| `Parser.output_stmt` | `self` | Служебная процедура output_stmt; см. реализацию в указанном модуле. |
| `Parser.binary` | `self, name, child, ops` | Служебная процедура binary; см. реализацию в указанном модуле. |
| `Parser.expression` | `self` | Обрабатывает выражение согласно уровню анализа |
| `Parser.operand` | `self` | Служебная процедура operand; см. реализацию в указанном модуле. |
| `Parser.term` | `self` | Служебная процедура term; см. реализацию в указанном модуле. |
| `Parser.factor` | `self` | Служебная процедура factor; см. реализацию в указанном модуле. |

## compiler/poliz.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `Program.export` | `self` | Формирует текстовое представление |
| `Generator.generate` | `self, tree` | Проверяет семантику и возвращает Program |
| `Generator.free` | `self` | Служебная процедура free; см. реализацию в указанном модуле. |
| `Generator.emit` | `self, n, k, text, value=None` | Добавляет Instruction |
| `Generator.op` | `self, s` | Служебная процедура op; см. реализацию в указанном модуле. |
| `Generator.label` | `self, p=0` | Служебная процедура label; см. реализацию в указанном модуле. |
| `Generator.patch` | `self, pos` | Заполняет метку текущей свободной позицией |
| `Generator.var` | `self, n, address=False` | Служебная процедура var; см. реализацию в указанном модуле. |
| `Generator.ref` | `self, i, name, address=False` | Служебная процедура ref; см. реализацию в указанном модуле. |
| `Generator.one` | `self` | Служебная процедура one; см. реализацию в указанном модуле. |
| `Generator.expr` | `self, n` | Служебная процедура expr; см. реализацию в указанном модуле. |
| `Generator.statement` | `self, n` | Обрабатывает оператор согласно уровню анализа |

## compiler/semantic.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `first_token` | `node` | Служебная процедура first_token; см. реализацию в указанном модуле. |
| `compatible` | `target, source` | Служебная процедура compatible; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.analyze` | `self, tree` | Проверяет дерево и возвращает анализатор с TI и трассой |
| `SemanticAnalyzer.fail` | `self, n, msg` | Служебная процедура fail; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.record` | `self, action` | Служебная процедура record; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.push` | `self, v, action` | Служебная процедура push; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.symbol` | `self, n, read=False` | Служебная процедура symbol; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.declaration` | `self, n` | Служебная процедура declaration; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.expression` | `self, n` | Обрабатывает выражение согласно уровню анализа |
| `SemanticAnalyzer.eval_type` | `self, n` | Служебная процедура eval_type; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.assignment` | `self, n` | Служебная процедура assignment; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.condition` | `self, n` | Служебная процедура condition; см. реализацию в указанном модуле. |
| `SemanticAnalyzer.statement` | `self, n` | Обрабатывает оператор согласно уровню анализа |
| `SemanticAnalyzer.export` | `self` | Формирует текстовое представление |

## gui/editor.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `Editor.__init__` | `self, parent` | Служебная процедура __init__; см. реализацию в указанном модуле. |
| `Editor.scroll` | `self, *args` | Служебная процедура scroll; см. реализацию в указанном модуле. |
| `Editor.redraw` | `self` | Обновляет номера строк |
| `Editor.theme` | `self, dark` | Служебная процедура theme; см. реализацию в указанном модуле. |
| `Editor.highlight` | `self` | Обновляет подсветку редактора |

## gui/__init__.py
| Процедура | Параметры | Назначение |
|---|---|---|

## main.py
| Процедура | Параметры | Назначение |
|---|---|---|
| `main` | `test_hook=None` | Создаёт главное окно и цикл событий |
