# Структуры данных
| Структура | Поля / типы | Назначение |
|---|---|---|
| Token | text:str, table:int, index:int, line:int, column:int, value:object | Лексема, координаты с 1 |
| Node | name:str, children:tuple, token:Token или None | Дерево разбора |
| Symbol (semantic) | index:int, name:str, type:str или None, address:int или None | TI, адрес с 0 |
| TOP | dict[(операция, тип1, тип2), тип] | 44 разрешённых сочетания |
| Instruction | table:int, index:int, text:str, value:object | Элемент ПОЛИЗа |
| Program | code:tuple, symbols:tuple, constants:tuple | Вход интерпретатора |
| Address | index:int | Индекс TI, не физический адрес |
| Label | position:int | Позиция ПОЛИЗа с 1 |
| Step | position, command, next_position, stack, memory, output | Снимок после команды |
| memory | list | Значения или None до записи |
| stack | list | Операнды, адреса, метки |
| trace | list[Step] | История исполнения |
Вход: UTF-8 текст программы и предварительно заданные значения через пробел. Выход: таблицы, дерево, вывод, семантическая трасса, ПОЛИЗ, результаты исполнения; экспорт UTF-8 TXT. Трасса хранит снимки памяти и вывода, поэтому потребление памяти растёт с числом команд и объёмом данных. Минимальный объём ОЗУ не измерялся.
