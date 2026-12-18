"""ast_nodes.py — узлы абстрактного синтаксического дерева (АСТ)."""


class Node:
    """Базовый узел АСТ: автоматически сохраняет имя класса в self.kind и переданные поля."""

    def __init__(self, kind: str = None, **attrs):
        self.kind = kind if kind is not None else self.__class__.__name__
        for k, v in attrs.items():
            setattr(self, k, v)


class Программа(Node): pass
class Объявл(Node): pass
class Присв(Node): pass
class Если(Node): pass
class Пока(Node): pass
class Печать(Node): pass
class Возврат(Node): pass
class Блок(Node): pass
class Биноп(Node): pass
class Уноп(Node): pass
class Постфикс(Node): pass
class Число(Node): pass
class Булево(Node): pass
class Строка(Node): pass
class Имя(Node): pass
