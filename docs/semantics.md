# Семантические соглашения варианта 116

Основа: к.р.ДневноеО_2026.pdf, с. 23–27, таблицы 2.1–2.2, пункты 8–10 задания. Пример методички использует int и bool; правила для float и смешанных типов ниже являются проектными решениями.

Анализ выполняется отдельным обходом дерева рекурсивного спуска, после синтаксической проверки. TI сохраняет индексы лексического анализатора; адреса — условные номера ячеек с нуля в порядке объявления. Объявление должно предшествовать использованию; повторное объявление запрещено. Присваивание разрешает одинаковые типы и расширение int → float. Ввод и присваивание инициализируют переменную. Для if учитывается пересечение множеств инициализированных переменных обеих ветвей; тело цикла может не выполниться. Анализ консервативен и не вычисляет условия. Счётчик и граница for — int. Условия if/while — bool. Унарная ~ — только bool. Бинарные цепочки сворачиваются слева направо в пределах одного приоритета. Деление всегда даёт float; проверка нуля относится к будущему интерпретатору. Вложенные блоки не вводят область видимости. Стек выражений хранит типы и операции, вершина справа. Таблица TOP содержит только допустимые сочетания; остальные запрещены.

## TOP

| Операция | Тип 1 | Тип 2 | Результат |
|---|---|---|---|
| / | float | float | float |
| / | float | int | float |
| / | int | float | float |
| / | int | int | float |
| EQ | bool | bool | bool |
| EQ | float | float | bool |
| EQ | float | int | bool |
| EQ | int | float | bool |
| EQ | int | int | bool |
| GE | float | float | bool |
| GE | float | int | bool |
| GE | int | float | bool |
| GE | int | int | bool |
| GT | float | float | bool |
| GT | float | int | bool |
| GT | int | float | bool |
| GT | int | int | bool |
| LE | float | float | bool |
| LE | float | int | bool |
| LE | int | float | bool |
| LE | int | int | bool |
| LT | float | float | bool |
| LT | float | int | bool |
| LT | int | float | bool |
| LT | int | int | bool |
| NE | bool | bool | bool |
| NE | float | float | bool |
| NE | float | int | bool |
| NE | int | float | bool |
| NE | int | int | bool |
| and | bool | bool | bool |
| min | float | float | float |
| min | float | int | float |
| min | int | float | float |
| min | int | int | int |
| mult | float | float | float |
| mult | float | int | float |
| mult | int | float | float |
| mult | int | int | int |
| or | bool | bool | bool |
| plus | float | float | float |
| plus | float | int | float |
| plus | int | float | float |
| plus | int | int | int |
