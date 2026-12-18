import operator  # подключаем стандартные функции add, sub, mul и т. д. вместо длинного if/elif

# словарь: название команды ВМ -> функция, которая выполняет нужную операцию
OPS = {
    "ADD": operator.add, "SUB": operator.sub, "MUL": operator.mul,  # сложение, вычитание, умножение
    "DIV": operator.truediv, "MOD": operator.mod,  # деление и остаток от деления
    "EQ": operator.eq, "NEQ": operator.ne, "LT": operator.lt,  # равно, не равно, меньше
    "GT": operator.gt, "LE": operator.le, "GE": operator.ge,  # больше, меньше или равно, больше или равно
    "AND": lambda a, b: bool(a and b), "OR": lambda a, b: bool(a or b),  # логические И и ИЛИ
}


def run(compiler, capture=False):  # главная функция: запускает байткод на стековой ВМ
    stack, out = [], []  # stack — стек вычислений, out — список вывода (нужен для тестов)
    vars_ = [None] * len(compiler.names)  # создаём массив переменных по числу имён из компилятора
    code, consts = compiler.code, compiler.consts  # короткие ссылки на инструкции и пул констант
    ip = 0  # instruction pointer — номер текущей выполняемой команды

    while ip < len(code):  # крутимся в цикле, пока не дойдём до конца байткода
        op, arg = code[ip].op, code[ip].arg  # достаём название команды и её аргумент
        ip += 1  # сразу сдвигаем указатель на следующую команду (при переходе перезапишем)

        if op == "LOAD_CONST":  # загрузка константы из пула
            stack.append(consts[arg])  # берём константу по индексу и кладём на вершину стека
        elif op == "LOAD_VAR":  # загрузка переменной
            stack.append(vars_[arg])  # берём значение переменной по индексу и кладём на стек
        elif op == "STORE_VAR":  # сохранение в переменную
            vars_[arg] = stack.pop()  # снимаем верхнее значение со стека и записываем в переменную
        elif op == "UMINUS":  # унарный минус (-x)
            stack.append(-stack.pop())  # снимаем число, меняем знак и кладём обратно
        elif op == "UPLUS":  # унарный плюс (+x)
            stack.append(+stack.pop())  # снимаем число и кладём обратно с тем же знаком
        elif op == "NOT":  # логическое отрицание (!x)
            stack.append(not stack.pop())  # снимаем значение, инвертируем (True/False) и кладём обратно
        elif op in OPS:  # если это любая бинарная операция из словаря OPS
            r, l = stack.pop(), stack.pop()  # ВАЖНО: сначала снимаем ПРАВЫЙ операнд, потом ЛЕВЫЙ!
            if op in ("DIV", "MOD") and r == 0:  # проверяем, не делим ли мы на ноль
                raise ZeroDivisionError("деление на ноль")  # если ноль — останавливаемся с ошибкой
            stack.append(OPS[op](l, r))  # считаем (l op r) и кладём результат на вершину стека
        elif op == "JUMP_IF_FALSE":  # условный переход вперёд (для если/пока)
            if not stack.pop():  # снимаем условие со стека; если оно ложно
                ip = arg  # прыгаем на индекс команды, записанный в arg
        elif op in ("JUMP_FWD", "LOOP"):  # безусловный переход вперёд или назад (в конце цикла)
            ip = arg  # просто переставляем указатель на нужную инструкцию
        elif op == "PRINT":  # печать значения
            val = stack.pop()  # снимаем значение с вершины стека
            out.append(val) if capture else print(val)  # в тестах кладём в список, иначе печатаем на экран
        elif op == "HALT":  # команда остановки программы
            break  # выходим из цикла while
        else:  # если попалась незнакомая команда
            raise RuntimeError(f"неизвестная инструкция: {op}")  # кидаем ошибку времени выполнения

    if stack:  # проверяем инвариант стека: после HALT стек обязан быть пустым
        raise RuntimeError(f"стек не пуст после HALT: {len(stack)}")  # если что-то осталось — ошибка
    return out  # возвращаем список перехваченных значений (пустой в обычном режиме)