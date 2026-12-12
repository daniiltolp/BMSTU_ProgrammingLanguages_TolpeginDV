from math import tan
import turtle as tr


def f2t(x, x1, y1, x2, y2):
    '''Задание линейной функции по двум точкам'''
    k = (y2 - y1) / (x2 - x1)
    b = y1 - k * x1
    return k * x + b


def Fun1(x):
    """
    Кривая из лаб. 3 Задание 1
    """
    if (x >= -5) and (x <= -2):
        y = f2t(x, -5, -1, -2, 0)
    elif (x > -2) and (x <= 2):
        y = tan(x / 2)
    elif (x > 2) and (x <= 5):
        y = f2t(x, 3, 0, 5, 1)
    else:
        y = None
    return (y)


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
    for i in range(aX[0], aX[1]):
        if i == 0: continue
        tr.goto(i, -0.1)
        tr.down()
        tr.goto(i, 0.1)
        tr.write(str(i))
        tr.up()

    for i in range(aY[0], aY[1]):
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
    aX = [-7, 7]  # левая и правая границы
    aY = [-3, 3]  # нижняя и верхняя границы

    Dx = 800  # ширина окна
    Dy = Dx / ((aX[1] - aX[0]) / (aY[1] - aY[0]))  # высота окна
    tr.setup(Dx, Dy)
    tr.reset()

    Nmax = 1000  # Число точек рисования

    tr.setworldcoordinates(aX[0], aY[0], aX[1], aY[1])  # Установка мировой системы координат

    tr.title("Lab 7_1")  # Подпись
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
    dx = (aX[1] - aX[0]) / Nmax  # шаг

    x = aX[0]  # в начало
    y = Fun1(x)
    tr.goto(x, y or 0)

    tr.down()
    while x <= aX[1]:
        prev_x = x
        x = x + dx
        if (prev_x <= -2 and x > -2) or (prev_x < 2 and x >= 2):
            tr.up()
            continue
        y = Fun1(x)

        if (y is None):
            tr.up()
            continue
        else:
            tr.goto(x, y)
            tr.down()
    tr.done()


if __name__ == "__main__":
    main()
