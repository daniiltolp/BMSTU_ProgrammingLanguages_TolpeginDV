from lexer import Lexer
from parser import Parser
from compiler import Compiler
from vm import run
from main import compile_file
import tempfile  # для временного файла в тесте варианта 23
from pathlib import Path


def run_src(src):  #  компилирует строку и сразу запускает на ВМ
    tree = Parser(Lexer(src).tokenize()).parse_program()
    c = Compiler()
    c.compile_program(tree)
    return c, run(c, capture=True)


# 1. Эталон: x = 3; печать(x * x + 1)
c, out = run_src("программа Т { x: целое = 3; печать(x * x + 1); } конец")
assert [i.op for i in c.code] == [
    "LOAD_CONST", "STORE_VAR", "LOAD_VAR", "LOAD_VAR", "MUL", "LOAD_CONST", "ADD", "PRINT", "HALT"
]
assert out == [10]

# 2. Порядок операндов SUB / DIV (проверяем, что left и right не перепутаны)
assert run_src("программа Т { печать(10 - 3); печать(20 / 4); } конец")[1] == [7, 5.0]

# 3. Проверка if/else и цикла while
_, out = run_src("""
программа Т {
    s: целое = 0; i: целое = 1;
    пока i <= 5 { если i % 2 == 1 { s += i; } иначе { s += i * 2; } i++; }
    печать(s);
} конец""")
assert out == [21]

# 4. Вариант 23: чтение и компиляция из файла
with tempfile.NamedTemporaryFile("w", suffix=".src", encoding="utf-8", delete=False) as f:
    f.write("программа Ф { а: целое = 7; печать(а * 6); } конец")
    p = Path(f.name)
try:
    assert run(compile_file(p), capture=True) == [42]
finally:
    p.unlink(missing_ok=True)  # удаляем временный файл после теста

print("Все тесты пройдены!")
