"""main.py — точка входа лексического анализатора языка «Бауманец» (Вариант 8).

Запуск:
    python3 main.py <путь_к_файлу>
"""

import sys
from pathlib import Path

from tokens import Token
from lexer import Lexer, LexError

SEPARATOR = "_"


def print_token_table(tokens: list[Token]) -> None:
    """Форматирует и выводит в консоль выровненную таблицу всех распознанных токенов."""
    header = f"{'№':>4}  {'Тип':<8}  {'Значение':<30}  {'Строка':>6}  {'Столбец':>7}"
    print(header)
    print(SEPARATOR * len(header))
    for number, token in enumerate(tokens, start=1):
        # Экранируем переносы строк и табуляции, чтобы многострочные токены не ломали таблицу
        display_val = token.value.replace("\n", "\\n").replace("\t", "\\t")
        print(
            f"{number:>4}  {token.type:<8}  {display_val:<30}  "
            f"{token.line:>6}  {token.col:>7}"
        )


def main() -> None:
    """Читает путь к файлу из аргументов командной строки, запускает лексер и обрабатывает ошибки."""
    if len(sys.argv) < 2:
        print("Использование: python3 main.py <путь_к_файлу>", file=sys.stderr)
        sys.exit(1)

    source_path = Path(sys.argv[1])

    # Чтение исходного кода из файла в кодировке UTF-8
    try:
        source = source_path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Ошибка чтения файла: {error}", file=sys.stderr)
        sys.exit(1)

    # Запуск лексического анализа и вывод результата либо сообщения об ошибке
    try:
        tokens = Lexer(source).tokenize()
        print_token_table(tokens)
    except LexError as error:
        print(f"Ошибка лексического анализа: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()