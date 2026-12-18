"""parser.py — синтаксический анализатор языка «Бауманец» для лексера из ЛР 10 (Вариант 8)."""

# Импортируем класс Token из ЛР 10 (используются поля type, value, line, col)
from tokens import Token
# Импортируем все классы узлов абстрактного синтаксического дерева (АСТ)
from ast_nodes import (
    Программа, Объявл, Присв, Если, Пока, Печать, Возврат,
    Блок, Биноп, Уноп, Постфикс, Число, Булево, Строка, Имя, Node
)

# Множество допустимых типов данных при объявлении переменных
# (в лексере ЛР 10 они распознаются как обычные идентификаторы ID)
TYPES = {"целое", "цел", "вещ", "вещественное", "строка", "лог", "логическое"}


class ParseError(Exception):
    """Исключение, выбрасываемое при обнаружении синтаксической ошибки."""

    def __init__(self, msg: str, tok: Token):
        """Сохраняет текст причины ошибки и токен, на котором произошёл сбой."""
        super().__init__(msg)
        self.msg = msg   # текстовое описание ошибки
        self.tok = tok   # объект Token с координатами line и col

    def where(self) -> str:
        """Форматирует координаты сбойного токена в виде '[строка:столбец]'."""
        return f"[{self.tok.line}:{self.tok.col}]"

    def __str__(self) -> str:
        """Формирует итоговую строку ошибки для вывода в консоль."""
        return f"ParseError {self.where()}: {self.msg}"


class Parser:
    """Парсер рекурсивного спуска: проверяет грамматику и строит АСТ по списку токенов."""

    def __init__(self, toks: list[Token]):
        """Инициализирует парсер списком токенов и ставит курсор в начало (индекс 0)."""
        self.toks = toks  # входной поток токенов из Lexer.tokenize()
        self.pos = 0      # индекс текущего непрочитанного токена

    # --- Базовые методы навигации по потоку токенов ---

    def peek(self, k: int = 0) -> Token:
        """Просмотр токена на k позиций вперёд без сдвига курсора self.pos.

        Если индекс выходит за пределы списка, безопасно возвращает последний токен (EOF).
        """
        j = self.pos + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def next(self) -> Token:
        """Возвращает текущий токен и продвигает курсор на 1 вперёд (кроме EOF)."""
        t = self.peek()
        if t.type != "EOF":
            self.pos += 1
        return t

    def match(self, tok_type: str, val: str = None) -> Token | None:
        """Мягкая проверка текущего токена (для необязательных элементов грамматики).

        Если тип (и при необходимости значение) совпадает — поглощает токен и возвращает его.
        Если не совпадает — не сдвигает курсор и возвращает None без ошибки.
        """
        t = self.peek()
        if t.type == tok_type and (val is None or t.value == val):
            self.pos += 1
            return t
        return None

    def expect(self, tok_type: str, val: str = None) -> Token:
        """Жёсткая проверка текущего токена (для обязательных элементов грамматики).

        Вызывает match(); если токен не совпал — выбрасывает ParseError с точными координатами.
        """
        t = self.match(tok_type, val)
        if t is None:
            want = repr(val) if val is not None else tok_type
            raise ParseError(f"ожидалось {want}, получено {self.peek().value!r}", self.peek())
        return t

    def collect_meta(self) -> tuple[list[str], list[str]]:
        """Собирает все идущие подряд DOC-комментарии и @аннотации (Вариант 8).

        Возвращает кортеж из двух списков: (docs, annots), которые затем крепятся
        к узлу Программа или Объявл.
        """
        docs: list[str] = []
        annots: list[str] = []
        while self.peek().type in ("DOC", "ANNOT"):
            t = self.next()
            if t.type == "DOC":
                docs.append(t.value)
            else:
                annots.append(t.value)
        return docs, annots

    # --- Правила верхнего уровня ---

    def parse_program(self) -> Node:
        """Разбирает корневое правило: [DOC/ANNOT] программа ИМЯ { Операторы } конец EOF."""
        docs, annots = self.collect_meta()           # необязательные doc и @аннотации в начале файла
        self.expect("KW", "программа")               # обязательное ключевое слово 'программа'
        name = self.expect("ID")                     # обязательное имя программы
        self.expect("SEP", "{")                      # открывающая скобка тела программы
        body = self.parse_statements()               # разбор всех операторов внутри программы
        self.expect("SEP", "}")                      # закрывающая скобка тела программы
        self.expect("KW", "конец")                   # завершающее ключевое слово 'конец'
        self.expect("EOF")                           # проверка, что после 'конец' нет лишнего кода
        return Программа(name=name.value, body=body, docs=docs, annots=annots)

    def parse_statements(self) -> list[Node]:
        """Разбирает последовательность операторов (ноль и более) до '}' или конца файла EOF."""
        out: list[Node] = []
        while True:
            t = self.peek()
            if t.type == "EOF":
                break                                # достигнут конец файла
            if t.type == "SEP" and t.value == "}":
                break                                # скобку '}' забирает вызывающий метод (parse_block/program)
            out.append(self.parse_statement())       # разбираем один оператор и добавляем в список
        return out

    # --- Разбор отдельных операторов ---

    def parse_statement(self) -> Node:
        """Определяет по первому (и иногда второму) токену, какой оператор сейчас начинается."""
        # Если строка начинается с DOC или ANNOT — за ними обязано идти объявление переменной (Вариант 8)
        if self.peek().type in ("DOC", "ANNOT"):
            docs, annots = self.collect_meta()
            # Проверяем, что далее идёт шаблон 'ИДЕНТ :' (объявление)
            if self.peek().type == "ID" and self.peek(1).type == "SEP" and self.peek(1).value == ":":
                return self.parse_decl(docs=docs, annots=annots)
            raise ParseError(
                f"аннотации и doc-комментарии допустимы только перед объявлением, получено {self.peek().value!r}",
                self.peek()
            )

        t = self.peek()
        if t.type == "KW" and t.value == "если":
            return self.parse_if()
        if t.type == "KW" and t.value == "пока":
            return self.parse_while()
        if t.type == "KW" and t.value == "возврат":
            return self.parse_return()
        if t.type == "SEP" and t.value == "{":
            return self.parse_block()
        if t.type == "ID" and t.value == "печать":
            return self.parse_print()
        if t.type == "ID":
            # Смотрим на 1 токен вперёд (lookahead), чтобы отличить объявление от присваивания
            nxt = self.peek(1)
            if nxt.type == "SEP" and nxt.value == ":":
                return self.parse_decl()             # 'x : целое ...'
            return self.parse_assign()               # 'x = ...' или 'x++;'
        raise ParseError(f"неожиданный токен {t.value!r}", t)

    def parse_block(self) -> Node:
        """Разбирает составной блок операторов: { СписокОператоров }."""
        self.expect("SEP", "{")
        body = self.parse_statements()
        self.expect("SEP", "}")
        return Блок(body=body)

    def parse_decl(self, docs: list[str] = None, annots: list[str] = None) -> Node:
        """Разбирает объявление переменной: ИМЯ : ТИП [= Выражение] ;"""
        name = self.expect("ID")                     # имя переменной
        self.expect("SEP", ":")                      # обязательное двоеточие
        t = self.peek()
        if t.type == "ID" and t.value in TYPES:
            self.pos += 1
            typ = t.value                            # сохраняем название типа
        else:
            raise ParseError(f"ожидался тип переменной, получено {t.value!r}", t)
        init = None                                  # инициализация необязательна
        if self.match("OP", "="):
            init = self.parse_expression()           # если есть '=', разбираем выражение
        self.expect("SEP", ";")                      # обязательная точка с запятой
        return Объявл(name=name.value, typ=typ, init=init, docs=docs or [], annots=annots or [])

    def parse_assign(self) -> Node:
        """Разбирает присваивание (ИМЯ = | += | -= Выражение ;) или инкремент (ИМЯ++;)."""
        name = self.expect("ID")                     # имя переменной слева
        t = self.peek()
        # Постфиксный инкремент: счёт++;
        if t.type == "OP" and t.value == "++":
            self.pos += 1
            self.expect("SEP", ";")
            return Постфикс(name=name.value, op="++")
        # Обычное и составное присваивание
        if t.type == "OP" and t.value in ("=", "+=", "-="):
            self.pos += 1
            expr = self.parse_expression()           # правая часть присваивания
            self.expect("SEP", ";")
            return Присв(name=name.value, op=t.value, expr=expr)
        raise ParseError(f"ожидался оператор присваивания, получено {t.value!r}", t)

    def parse_if(self) -> Node:
        """Разбирает условный оператор: если Выражение { ... } [иначе { ... }]."""
        self.next()                                  # пропускаем 'если'
        cond = self.parse_expression()               # условие (скобки допустимы, но не обязательны)
        self.expect("SEP", "{")
        then = self.parse_statements()               # ветка 'то'
        self.expect("SEP", "}")
        els = None
        if self.match("KW", "иначе"):                # необязательная ветка 'иначе'
            self.expect("SEP", "{")
            els = self.parse_statements()
            self.expect("SEP", "}")
        return Если(cond=cond, then=then, els=els)

    def parse_while(self) -> Node:
        """Разбирает цикл: пока Выражение { СписокОператоров }."""
        self.next()                                  # пропускаем 'пока'
        cond = self.parse_expression()               # условие продолжения цикла
        self.expect("SEP", "{")
        body = self.parse_statements()               # тело цикла
        self.expect("SEP", "}")
        return Пока(cond=cond, body=body)

    def parse_print(self) -> Node:
        """Разбирает оператор вывода: печать; или печать(арг1, арг2, ...);"""
        self.expect("ID", "печать")
        args: list[Node] = []
        # В лексере из ЛР 10 круглые скобки '(' и ')' имеют тип SEP
        if self.match("SEP", "("):
            if not (self.peek().type == "SEP" and self.peek().value == ")"):
                args.append(self.parse_expression()) # первый аргумент
                while self.match("SEP", ","):        # остальные аргументы через запятую
                    args.append(self.parse_expression())
            self.expect("SEP", ")")
        self.expect("SEP", ";")
        return Печать(args=args)

    def parse_return(self) -> Node:
        """Разбирает оператор возврата: возврат; или возврат Выражение;"""
        self.next()                                  # пропускаем 'возврат'
        expr = None
        # Если сразу идёт ';', возвращаемого значения нет
        if not (self.peek().type == "SEP" and self.peek().value == ";"):
            expr = self.parse_expression()
        self.expect("SEP", ";")
        return Возврат(expr=expr)

    # --- Выражения: цепочка методов кодирует приоритет операций ---
    # Чем глубже метод в цепочке, тем выше приоритет его операций.
    # Цикл while реализует левую ассоциативность: 1 - 2 - 3 -> ((1 - 2) - 3).

    def parse_expression(self) -> Node:
        """Точка входа для разбора любого выражения (начинается с самого слабого приоритета)."""
        return self.parse_or()

    def parse_or(self) -> Node:
        """Уровень 1 (самый слабый): логическое ИЛИ ('||')."""
        node = self.parse_and()
        while self.peek().type == "OP" and self.peek().value == "||":
            op = self.next().value
            node = Биноп(op=op, l=node, r=self.parse_and())
        return node

    def parse_and(self) -> Node:
        """Уровень 2: логическое И ('&&')."""
        node = self.parse_cmp()
        while self.peek().type == "OP" and self.peek().value == "&&":
            op = self.next().value
            node = Биноп(op=op, l=node, r=self.parse_cmp())
        return node

    def parse_cmp(self) -> Node:
        """Уровень 3: операции сравнения ('==', '!=', '<', '>', '<=', '>=')."""
        node = self.parse_sum()
        while self.peek().type == "OP" and self.peek().value in ("==", "!=", "<", ">", "<=", ">="):
            op = self.next().value
            node = Биноп(op=op, l=node, r=self.parse_sum())
        return node

    def parse_sum(self) -> Node:
        """Уровень 4: сложение и вычитание ('+', '-')."""
        node = self.parse_term()
        while self.peek().type == "OP" and self.peek().value in ("+", "-"):
            op = self.next().value
            node = Биноп(op=op, l=node, r=self.parse_term())
        return node

    def parse_term(self) -> Node:
        """Уровень 5: умножение, деление и остаток ('*', '/', '%')."""
        node = self.parse_unary()
        while self.peek().type == "OP" and self.peek().value in ("*", "/", "%"):
            op = self.next().value
            node = Биноп(op=op, l=node, r=self.parse_unary())
        return node

    def parse_unary(self) -> Node:
        """Уровень 6 (самый сильный из операторов): унарные '!', '-', '+'."""
        t = self.peek()
        if t.type == "OP" and t.value in ("!", "-", "+"):
            self.pos += 1
            return Уноп(op=t.value, operand=self.parse_unary())  # рекурсия для цепочек вида '--x' или '!!a'
        return self.parse_primary()

    def parse_primary(self) -> Node:
        """Базовый уровень: числа, строки, булевы значения, переменные и выражения в скобках."""
        t = self.peek()
        if t.type == "INT":
            self.pos += 1
            # int(val, 0) автоматически понимает десятичные, 0x- и 0b-литералы из ЛР 10
            return Число(value=int(t.value, 0))
        if t.type == "FLOAT":
            self.pos += 1
            return Число(value=float(t.value))
        if t.type == "STR":
            self.pos += 1
            return Строка(value=t.value)
        if t.type == "KW" and t.value in ("истина", "ложь"):
            self.pos += 1
            return Булево(value=(t.value == "истина"))
        if t.type == "ID":
            self.pos += 1
            return Имя(name=t.value)
        if t.type == "SEP" and t.value == "(":
            self.pos += 1
            node = self.parse_expression()           # рекурсивно разбираем выражение внутри скобок
            self.expect("SEP", ")")                  # требуем закрывающую скобку
            return node
        raise ParseError(f"неожиданный токен {t.value!r}", t)
