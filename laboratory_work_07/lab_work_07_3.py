import turtle as tr


def Fun3(x, eps=1e-3):
    """
    Вычисление значения функции через ряд из лаб. 3 Задание 3 (вариант 23)
    """
    if (2 * x + 1) ** 2 <= 1:
        return None

    n = 0
    an = 2.0 / (2 * x + 1)
    y = an

    while True:
        k = (2 * n + 1) / ((2 * n + 3) * ((2 * x + 1) ** 2))
        an = an * k
        y += an
        n += 1
        if abs(an) < eps:
            break

    return y


def Axis(aX, aY):
    """ Рисование осей """
    tr.up()

    tr.goto(aX[0], 0)
    tr.down()
    tr.goto(aX[1], 0)
    tr.up()
    tr.goto(aX[1] - 0.5, -0.8)
    tr.write('X', font=("Arial", 14, "normal"))

    tr.goto(0, aY[0])
    tr.down()
    tr.goto(0, aY[1])
    tr.up()
    tr.goto(0.5, aY[1] - 0.5)
    tr.write('Y', font=("Arial", 14, "normal"))


def Mark(aX, aY):
    """ Маркировка осей. """
    tr.goto(0.1, -0.3)
    tr.write("0")
    for i in range(int(aX[0]), int(aX[1])):
        if i == 0: continue
        tr.goto(i, -0.1)
        tr.down()
        tr.goto(i, 0.1)
        tr.write(str(i))
        tr.up()

    for i in range(int(aY[0]), int(aY[1])):
        if i == 0: continue
        tr.goto(-0.1, i)
        tr.down()
        tr.goto(0.1, i)
        tr.write(str(i))
        tr.up()


def Arrow(size=1):
    tr.pendown()
    tr.left(150)  # Разворот назад под углом 30 градусов (180 - 30)
    tr.forward(size)  # Первое крыло
    tr.backward(size)
    tr.right(300)  # Поворот на другое крыло (2 * 150)
    tr.forward(size)  # Второе крыло
    tr.backward(size)
    tr.left(150)  # Возвращаем черепашку в исходное направление
    tr.pu()


def main():
    xb = float(input("Введите Xbeg = "))
    xe = float(input("Введите Xend = "))
    eps = 1e-3  # точность вычисления ряда по заданию

    Nmax = 1000  # Число точек рисования
    dx = (xe - xb) / Nmax  # шаг

    # Предварительный расчёт точек для определения границ по оси Y
    xs = []
    ys = []
    x = xb
    while x <= xe:
        y = Fun3(x, eps)
        xs.append(x)
        ys.append(y)
        x = x + dx

    valid_y = [val for val in ys if val is not None]
    if len(valid_y) == 0:
        print("На заданном интервале ряд расходится.")
        return

    ymin = min(valid_y)
    ymax = max(valid_y)

    # Границы мировой системы координат с запасом для осей и подписей
    aX = [min(0, int(xb)) - 1, max(0, int(xe)) + 2]
    aY = [min(0, int(ymin)) - 1, max(0, int(ymax)) + 2]

    Dx = 800  # ширина окна
    Dy = Dx / ((aX[1] - aX[0]) / (aY[1] - aY[0]))  # высота окна
    tr.setup(Dx, Dy)
    tr.reset()

    tr.setworldcoordinates(aX[0], aY[0], aX[1], aY[1])  # Установка мировой системы координат

    tr.title("Lab 7_3")  # Подпись
    tr.width(2)  # толщина линии

    tr.color("black", "black")  # цвет и заливка

    tr.hideturtle()  # сделали черепаху невидимой
    tr.tracer(0, 0)  # без задержек

    # рисуем оси
    Axis(aX, aY)
    # рисуем деления оси
    Mark(aX, aY)
    # рисуем стрелки
    tr.goto(aX[1], 0)
    tr.setheading(0)
    Arrow(0.5)
    tr.goto(0, aY[1])
    tr.setheading(90)
    Arrow(0.5)

    tr.color("green")  # цвет линии
    tr.width(3)  # толщина линии

    tr.up()
    for i in range(len(xs)):
        if ys[i] is None:
            tr.up()
            continue
        else:
            tr.goto(xs[i], ys[i])
            tr.down()

    tr.done()


if __name__ == "__main__":
    main()
