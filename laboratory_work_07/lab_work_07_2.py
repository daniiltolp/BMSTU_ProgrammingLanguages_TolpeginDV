from random import uniform
import turtle as tr


def Fun2(x, y, r):
    """
    Проверка попадания точки в заштрихованную область
    """
    in_circle = (x ** 2 + y ** 2) <= r ** 2
    obl1 = (0 <= x <= r) and (-r <= y <= 0) and in_circle
    obl2 = (-r <= x <= 0) and (0 <= y <= r) and not in_circle
    if (obl1 or obl2):
        flag = 1
    else:
        flag = 0
    return (flag)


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
    R = float(input("Введите R = "))

    aX = [-int(R) - 1, int(R) + 1]  # левая и правая границы
    aY = [-int(R) - 1, int(R) + 1]  # нижняя и верхняя границы

    Dx = 800  # ширина окна
    Dy = Dx / ((aX[1] - aX[0]) / (aY[1] - aY[0]))  # высота окна
    tr.setup(Dx, Dy)
    tr.reset()

    Nmax = 10000  # Число точек рисования

    tr.setworldcoordinates(aX[0], aY[0], aX[1], aY[1])  # Установка мировой системы координат

    tr.title("Lab 7_2")  # Подпись
    tr.width(2)  # толщина линии

    tr.color("black", "black")  # цвет и заливка

    tr.hideturtle()  # сделали черепаху невидимой
    tr.tracer(0, 0)  # без задержек

    tr.up()
    mfun = 0  # точек попало в заштрихованную область
    for n in range(Nmax):
        x = uniform(aX[0], aX[1])  # случайная координата X
        y = uniform(aY[0], aY[1])  # случайная координата Y
        tr.goto(x, y)
        if (Fun2(x, y, R) != 0):
            tr.dot(3, "green")
            mfun = mfun + 1
        else:
            tr.dot(3, "#ffccff")

    tr.color("blue", "blue")  # цвет и заливка осей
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

    # расчет площадей
    Sf = (aX[1] - aX[0]) * (aY[1] - aY[0]) * mfun / Nmax
    S_real = R ** 2
    Er = (Sf / S_real) * 100

    tr.goto(aX[0] + 0.5, aY[1] - 1.5)
    fstr = "N  = {0:8d}\nNf = {1:8d}\nSf = {2:8.2f}\nEr = {3:7.2f}%"
    meseg = fstr.format(Nmax, mfun, Sf, Er)
    tr.write(meseg, font=("Arial", 12, "bold"))
    print(meseg)

    tr.done()


if __name__ == "__main__":
    main()
