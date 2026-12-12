from tokens import Token

# Словарь ключевых слов базового языка «Бауманец»
KEYWORDS = {
    "если", "иначе", "пока", "возврат",
    "функция", "истина", "ложь", "программа", "конец"
}

# Множества односимвольных и двухсимвольных операторов, а также разделителей
SINGLE_OPS = set("+-*/%=<>!")
DOUBLE_OPS = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++"}
SEPARATORS = set("(){}[],;.:")


class LexError(Exception):
    """Исключение, выбрасываемое при обнаружении лексической ошибки в коде."""

    def __init__(self, msg: str, line: int, col: int):
        """Сохраняет описание причины ошибки и координаты места сбоя."""
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self) -> str:
        """Форматирует координаты ошибки в виде '[строка:столбец]'."""
        return f"[{self.line}:{self.col}]"

    def __str__(self) -> str:
        """Формирует итоговое читаемое сообщение об ошибке при выводе."""
        return f"LexError {self.where()}: {self.msg}"


class Lexer:
    """Лексический анализатор языка «Бауманец».

    Выполняет посимвольный проход по исходному тексту программы и преобразует
    его в последовательность токенов с проверкой лексической корректности.
    """

    def __init__(self, source: str):
        """Инициализирует состояние лексера: текст, индекс символа, строку и столбец."""
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def advance(self) -> str:
        """Считывает текущий символ, сдвигает указатель вперёд и обновляет координаты."""
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def peek(self, offset: int = 0) -> str:
        """Просматривает символ на расстоянии offset вперёд без сдвига позиции."""
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def tokenize(self) -> list[Token]:
        """Главный цикл разбора: распределяет символы по категориям и собирает список токенов."""
        tokens: list[Token] = []
        while self.pos < len(self.src):
            ch = self.peek()

            if ch.isspace():
                # Пробельные символы и переводы строк пропускаются без создания токенов
                self.advance()
            elif ch == "/" and self.peek(1) == "/":
                self.skip_line_comment()
            # Документирующий комментарий /** ... */ проверяется ДО обычного /* ... */
            elif (
                ch == "/"
                and self.peek(1) == "*"
                and self.peek(2) == "*"
                and self.peek(3) != "/"
            ):
                tokens.append(self.read_doc_comment())
            elif ch == "/" and self.peek(1) == "*":
                self.skip_block_comment()
            elif ch == "@":
                tokens.append(self.read_annotation())
            elif ch.isdigit() or (ch == "." and self.peek(1).isdigit()):
                tokens.append(self.read_number())
            elif ch.isalpha() or ch == "_":
                tokens.append(self.read_identifier())
            elif ch == '"':
                tokens.append(self.read_string())
            elif ch in SEPARATORS:
                line, col = self.line, self.col
                tokens.append(Token("SEP", self.advance(), line, col))
            elif ch in SINGLE_OPS:
                tokens.append(self.read_operator())
            else:
                raise LexError(f"недопустимый символ {ch!r}", self.line, self.col)

        # Завершаем поток токенов маркером конца файла
        tokens.append(Token("EOF", "", self.line, self.col))
        return tokens

    def skip_line_comment(self) -> None:
        """Пропускает однострочный комментарий '// ...' до конца строки без создания токена."""
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self) -> None:
        """Пропускает обычный блочный комментарий '/* ... */' до первой пары '*/'."""
        line, col = self.line, self.col
        self.advance()  # пропускаем '/'
        self.advance()  # пропускаем '*'
        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        raise LexError("незакрытый блочный комментарий", line, col)

    def read_doc_comment(self) -> Token:
        """Считывает документирующий комментарий '/** ... */' и возвращает токен DOC."""
        line, col = self.line, self.col
        self.advance()  # пропускаем '/'
        self.advance()  # пропускаем первый '*'
        self.advance()  # пропускаем второй '*'
        parts: list[str] = []

        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return Token("DOC", "".join(parts).strip(), line, col)
            parts.append(self.advance())

        raise LexError("незакрытый документирующий комментарий", line, col)

    def read_annotation(self) -> Token:
        """Считывает аннотацию '@имя' и возвращает единый токен ANNOT."""
        line, col = self.line, self.col
        self.advance()  # поглощаем '@'

        # Сразу после '@' без пробела обязана стоять буква или подчёркивание
        first_ch = self.peek()
        if not (first_ch.isalpha() or first_ch == "_"):
            raise LexError("ожидается идентификатор после '@'", line, col)

        parts = ["@"]
        while self.peek().isalnum() or self.peek() == "_":
            parts.append(self.advance())

        return Token("ANNOT", "".join(parts), line, col)

    def read_operator(self) -> Token:
        """Распознаёт двухсимвольный или односимвольный оператор по принципу максимума."""
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()
        if two in DOUBLE_OPS:
            self.advance()
            return Token("OP", two, line, col)
        return Token("OP", one, line, col)

    def read_number(self) -> Token:
        """Считывает целые (10, 0x, 0b) и вещественные (с точкой или экспонентой) числа."""
        line, col, start = self.line, self.col, self.pos
        if self.peek() == "0" and self.peek(1) in "xXbB":
            # Шестнадцатеричные и двоичные целые литералы
            prefix = self.advance() + self.advance()
            digits = "0123456789abcdefABCDEF" if prefix.lower() == "0x" else "01"
            if self.peek() not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}", line, col)
            while self.peek() in digits:
                self.advance()
        else:
            # Десятичная целая, дробная и экспоненциальная части
            while self.peek().isdigit():
                self.advance()
            if self.peek() == "." and self.peek(1).isdigit():
                self.advance()
                while self.peek().isdigit():
                    self.advance()
            if self.peek() in "eE":
                self.advance()
                if self.peek() in "+-":
                    self.advance()
                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры в экспоненте", self.line, self.col)
                while self.peek().isdigit():
                    self.advance()

        lexeme = self.src[start:self.pos]
        kind = "FLOAT" if any(c in ".eE" for c in lexeme) else "INT"
        return Token(kind, lexeme, line, col)

    def read_identifier(self) -> Token:
        """Накапливает слово и определяет, является ли оно ключевым словом (KW) или именем (ID)."""
        line, col, start = self.line, self.col, self.pos
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        lexeme = self.src[start:self.pos]
        kind = "KW" if lexeme in KEYWORDS else "ID"
        return Token(kind, lexeme, line, col)

    def read_string(self) -> Token:
        """Считывает строковый литерал в двойных кавычках с обработкой escape-последовательностей."""
        line, col = self.line, self.col
        self.advance()  # пропускаем открывающую '"'
        parts: list[str] = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}

        while True:
            ch = self.peek()
            if ch == "":
                raise LexError("строка не закрыта до конца файла", line, col)
            if ch == "\n":
                raise LexError("перевод строки внутри литерала", self.line, self.col)
            if ch == '"':
                self.advance()
                return Token("STR", "".join(parts), line, col)
            if ch == "\\":
                self.advance()
                esc = self.peek()
                if esc not in escapes:
                    raise LexError(
                        f"неизвестная escape-последовательность \\{esc}",
                        self.line,
                        self.col,
                    )
                parts.append(escapes[esc])
                self.advance()
            else:
                parts.append(self.advance())