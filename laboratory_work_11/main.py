"""main.py — запуск лексера из ЛР 10, парсера и печать АСТ."""

import sys
from lexer import Lexer, LexError
from parser import Parser, ParseError


def dump(node, indent: int = 0) -> None:
    """Рекурсивная печать узлов АСТ."""
    pad = "  " * indent
    k = node.kind
    if k == "Число":
        print(f"{pad}Число [{node.value}]")
    elif k == "Булево":
        print(f"{pad}Булево [{node.value}]")
    elif k == "Строка":
        print(f"{pad}Строка [{node.value}]")
    elif k == "Имя":
        print(f"{pad}Имя [{node.name}]")
    elif k == "Биноп":
        print(f"{pad}Биноп [{node.op}]")
        dump(node.l, indent + 1)
        dump(node.r, indent + 1)
    elif k == "Уноп":
        print(f"{pad}Уноп [{node.op}]")
        dump(node.operand, indent + 1)
    elif k == "Постфикс":
        print(f"{pad}Постфикс [{node.name}{node.op}]")
    elif k == "Программа":
        for d in getattr(node, "docs", []):
            print(f"{pad}DOC [{d}]")
        for a in getattr(node, "annots", []):
            print(f"{pad}ANNOT [{a}]")
        print(f"{pad}Программа [{node.name}]")
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Объявл":
        for d in getattr(node, "docs", []):
            print(f"{pad}DOC [{d}]")
        for a in getattr(node, "annots", []):
            print(f"{pad}ANNOT [{a}]")
        print(f"{pad}Объявл [{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif k == "Присв":
        print(f"{pad}Присв [{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif k == "Если":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for s in node.then:
            dump(s, indent + 1)
        if node.els:
            print(f"{pad}иначе")
            for s in node.els:
                dump(s, indent + 1)
    elif k == "Пока":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Печать":
        print(f"{pad}Печать")
        for a in node.args:
            dump(a, indent + 1)
    elif k == "Возврат":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif k == "Блок":
        print(f"{pad}Блок")
        for s in node.body:
            dump(s, indent + 1)
    else:
        print(f"{pad}{k}")


def main() -> int:
    if len(sys.argv) < 2:
        print("использование: python3 main.py <файл.src>")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            src = f.read()
    except OSError as e:
        print(f"не удалось открыть файл: {e}")
        return 2

    try:
        toks = Lexer(src).tokenize()
    except LexError as e:
        print(e)
        return 1

    try:
        tree = Parser(toks).parse_program()
    except ParseError as e:
        print(e)
        return 1

    print("разбор завершён без ошибок")
    dump(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())
