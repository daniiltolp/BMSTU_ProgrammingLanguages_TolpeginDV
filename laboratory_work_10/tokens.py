from dataclasses import dataclass


@dataclass
class Token:
    """Модель данных одного распознанного токена (лексической единицы).

    Хранит категорию лексемы, её текстовое значение и точные координаты
    начала в исходном файле (номер строки и столбца, начиная с 1).
    """

    type: str   # KW, ID, INT, FLOAT, STR, OP, SEP, DOC, ANNOT, EOF
    value: str  # исходный текст лексемы (или содержимое для STR/DOC)
    line: int   # номер строки (с 1)
    col: int    # номер столбца (с 1)

    def __repr__(self) -> str:
        """Возвращает компактное строковое представление токена для отладки и логов."""
        return f"{self.type}({self.value!r}) [{self.line}:{self.col}]"