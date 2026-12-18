def disasm(compiler):  # функция печатает понятный листинг байткода
    names = {i: n for n, i in compiler.names.items()}  # переворачиваем словарь: теперь индекс -> имя переменной
    lines = []  # сюда будем складывать готовые строки листинга
    for i, ins in enumerate(compiler.code):  # перебираем все инструкции вместе с их номерами (0, 1, 2...)
        arg = "" if ins.arg is None else str(ins.arg)  # если аргумента нет — оставляем пусто, иначе переводим в строку
        note = f" ; {compiler.consts[ins.arg]!r}" if ins.op == "LOAD_CONST" else (  # для LOAD_CONST пишем саму константу
               f" ; {names[ins.arg]}" if ins.op in ("LOAD_VAR", "STORE_VAR") else "")  # для переменных пишем их имя
        lines.append(f"{i:2d}  {ins.op:<14} {arg:<4}{note}")  # красиво выравниваем колонками и добавляем строку
    return "\n".join(lines)  # склеиваем все строки через перевод строки и возвращаем