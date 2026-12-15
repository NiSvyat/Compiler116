# Контрольные примеры — вариант 116
Источник требований: к.р.ДневноеО_2026.pdf, с. 34, пункты 2 и 14.
Входы НОД: положительные целые; факториал: неотрицательное целое; делитель во входе sum ненулевой.
| Программа | Вход | Ожидалось | Получено | Команд |
|---|---|---|---|---:|
| sum | 5 10 | 15, 5, 50, 0.5 | 15, 5, 50, 0.5 | 21 |
| factorial | 5 | 120 | 120 | 104 |
| gcd | 48 18 | 6 | 6 | 86 |
| logic | 3 5 true | true, false, true, true, false, false, true, false, true | true, false, true, true, false, false, true, false, true | 42 |
| numbers | — | 5, 15, 25, 26, 0.5, 125.0, 0.01 | 5, 15, 25, 26, 0.5, 125.0, 0.01 | 18 |

## Ошибки
| Пример | Исходный текст (в begin/end) | Класс | Фактическое сообщение |
|---|---|---|---|
| lex_symbol | `displ @` | LexError | 1:13: Недопустимый символ: '@' |
| lex_comment | `{oops` | LexError | 1:7: Незакрытый комментарий |
| lex_binary | `displ 102B` | LexError | 1:13: Некорректное число: 102B |
| lex_octal | `displ 8O` | LexError | 1:13: Некорректное число: 8O |
| lex_hex | `displ 1GH` | LexError | 1:13: Некорректное число: 1GH |
| lex_real | `displ 1.` | LexError | 1:13: Некорректное число: 1. |
| lex_exponent | `displ 1E+` | LexError | 1:13: Некорректное число: 1E+ |
| lex_identifier | `displ a_b` | LexError | 1:14: Недопустимый символ: '_' |
| syntax_empty | `` | ParseError | 1:8: ожидалось оператор, получено 'end' |
| syntax_separator | `displ 1 displ 2` | ParseError | 1:15: ожидалось end, получено 'displ' |
| syntax_decl | `var x : int; x assign 1` | ParseError | 1:22: ожидалось :, получено 'assign' |
| syntax_factor | `displ (1` | ParseError | 1:16: ожидалось ), получено 'end' |
| syntax_if | `if true displ 1 end` | ParseError | 1:15: ожидалось then, получено 'displ' |
| syntax_while | `while true do displ 1` | ParseError | 1:29: ожидалось next, получено 'end' |
| syntax_for | `for i assign 1 do displ i` | ParseError | 1:22: ожидалось val, получено 'do' |
| syntax_block | `[displ 1; displ 2]` | ParseError | 1:15: ожидалось : / перевод строки / ], получено ';' |
| syntax_input | `enter` | ParseError | 1:13: ожидалось идентификатор, получено 'end' |
| syntax_output | `displ 1,` | ParseError | 1:16: ожидалось множитель, получено 'end' |
| semantic_undeclared | `x assign 1` | SemanticError | 1:7: Переменная x не объявлена |
| semantic_duplicate | `var x : int; x : bool;` | SemanticError | 1:20: Повторное объявление x |
| semantic_uninitialized | `var x : int;; displ x` | SemanticError | 1:27: Переменная x может быть не инициализирована |
| semantic_assign | `var x : int;; x assign 1.5` | SemanticError | 1:21: Нельзя присвоить float переменной типа int |
| semantic_binary | `displ true plus 1` | SemanticError | 1:18: Операция plus недопустима для bool, int |
| semantic_unary | `displ ~1` | SemanticError | 1:13: Операция ~ требует bool |
| semantic_if | `if 1 then displ 1 end` | SemanticError | 1:10: Условие должно иметь тип bool |
| semantic_while | `while 1 do displ 1 next` | SemanticError | 1:13: Условие должно иметь тип bool |
| semantic_counter | `var i : float;; for i assign 1 val 2 do displ i` | SemanticError | 1:27: Счётчик for должен иметь тип int |
| semantic_bound | `var i : int;; for i assign 1 val 2.5 do displ i` | SemanticError | 1:40: Граница for должна иметь тип int |
| semantic_branch | `var x : int;; if true then x assign 1 end; displ x` | SemanticError | 1:56: Переменная x может быть не инициализирована |
| runtime_zero | `displ 1 / 0` | ExecutionError | ПОЛИЗ 3: Деление на ноль |
| runtime_input | `var x : int;; enter x` | ExecutionError | ПОЛИЗ 2: Недостаточно входных данных: x |
| runtime_overflow | `displ 1E308 mult 1E308` | ExecutionError | ПОЛИЗ 3: Переполнение float |
| runtime_limit | `while true do displ 1 next` | ExecutionError | ПОЛИЗ 3: Превышен лимит команд |

Проверены 108 сочетаний типов и операций (12 × 3 × 3), из них 44 разрешены согласно TOP. Матрица тестируется относительно TOP, а не независимой спецификации.
Тесты выполнены локально под Xvfb; GitHub Actions ещё не запускались.
