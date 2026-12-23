import math
import tkinter as tk
from tkinter import messagebox

W = 700
H = 600


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def unit(a):
    n = math.sqrt(dot(a, a))
    return [x / n for x in a]


def cube():
    v = [[-1.5, -1.5, -1.5], [1.5, -1.5, -1.5], [1.5, 1.5, -1.5], [-1.5, 1.5, -1.5],
         [-1.5, -1.5, 1.5], [1.5, -1.5, 1.5], [1.5, 1.5, 1.5], [-1.5, 1.5, 1.5]]
    f = [[1, 2, 3, 4], [5, 6, 7, 8], [1, 2, 6, 5],
         [4, 3, 7, 8], [1, 4, 8, 5], [2, 3, 7, 6]]
    return v, f


def sphere():
    r = 2
    n = 12
    m = 8
    v = [[0, -r, 0]]
    for i in range(1, m):
        a = -math.pi / 2 + math.pi * i / m
        for j in range(n):
            b = 2 * math.pi * j / n
            v.append([round(r * math.cos(a) * math.cos(b), 4),
                      round(r * math.sin(a), 4),
                      round(r * math.cos(a) * math.sin(b), 4)])
    v.append([0, r, 0])
    f = []
    top = len(v)
    for j in range(n):
        k = (j + 1) % n
        f.append([1, 2 + j, 2 + k])
        for i in range(m - 2):
            s = 2 + i * n
            f.append([s + j, s + k, s + n + k, s + n + j])
        s = 2 + (m - 2) * n
        f.append([top, s + k, s + j])
    return v, f


def custom():
    v = [[-1.5, -1.5, -1], [1.5, -1.5, -1], [1.5, 0.5, -1], [0, 2, -1], [-1.5, 0.5, -1],
         [-1.5, -1.5, 1], [1.5, -1.5, 1], [1.5, 0.5, 1], [0, 2, 1], [-1.5, 0.5, 1]]
    f = [[1, 2, 3, 4, 5], [6, 7, 8, 9, 10], [1, 2, 7, 6], [2, 3, 8, 7],
         [3, 4, 9, 8], [4, 5, 10, 9], [5, 1, 6, 10]]
    return v, f


def det(m):
    return dot(m[0], cross(m[1], m[2]))


def method_system(p, s):
    m = [sub(q, s) for q in p[:3]]
    d = det(m)
    abc = []
    for i in range(3):
        t = [row[:] for row in m]
        for j in range(3):
            t[j][i] = -1
        abc.append(det(t) / d)
    return abc + [1 - dot(abc, s)]


def method_normal(p, s):
    n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
    return n + [-dot(n, p[0])]


def method_newell(p, s):
    a = b = c = 0
    for i in range(len(p)):
        x1, y1, z1 = p[i]
        x2, y2, z2 = p[(i + 1) % len(p)]
        a += (y1 - y2) * (z1 + z2)
        b += (z1 - z2) * (x1 + x2)
        c += (x1 - x2) * (y1 + y2)
    return [a, b, c, -dot([a, b, c], p[0])]


METHODS = [("Способ 1 (система уравнений)", method_system),
           ("Способ 2 (вектор нормали)", method_normal),
           ("Способ 3 (метод Ньюэла)", method_newell)]


def body_matrix(v, f, method):
    s = [sum(p[i] for p in v) / len(v) for i in range(3)]
    planes = []
    signs = []
    for face in f:
        plane = method([v[i - 1] for i in face], s)
        value = dot(s + [1], plane)
        signs.append(value)
        if value < 0:
            plane = [-x for x in plane]
        planes.append(plane)
    return planes, signs


def set_data(v, f):
    text.delete("1.0", tk.END)
    for p in v:
        text.insert(tk.END, "v " + " ".join(str(x) for x in p) + "\n")
    for face in f:
        text.insert(tk.END, "f " + " ".join(str(i) for i in face) + "\n")


def get_data():
    v = []
    f = []
    for line in text.get("1.0", tk.END).split("\n"):
        a = line.split()
        if not a:
            continue
        if a[0] == "v":
            v.append([float(x) for x in a[1:4]])
        elif a[0] == "f":
            f.append([int(x) for x in a[1:]])
    return v, f


def choose():
    set_data(*{"cube": cube, "sphere": sphere, "custom": custom}[shape.get()]())
    build()


def project(p, eye):
    dist = math.sqrt(dot(eye, eye))
    n = unit(eye)
    up = [0, 1, 0] if abs(n[1]) < 0.999 else [0, 0, -1]
    right = unit(cross(up, n))
    top = cross(n, right)
    depth = dist - dot(p, n)
    if depth < 0.1:
        return None
    k = dist / depth * scale.get()
    return W / 2 + dot(p, right) * k, H / 2 - dot(p, top) * k


def line(a, b, eye, **style):
    p = project(a, eye)
    q = project(b, eye)
    if p and q:
        canvas.create_line(*p, *q, **style)


def label(p, eye, value):
    q = project(p, eye)
    if q:
        canvas.create_text(q[0] + 8, q[1] - 8, text=value)


def draw_axes(eye):
    for i in range(-5, 5):
        for j in range(-5, 6):
            line([i, 0, j], [i + 1, 0, j], eye, fill="lightgray")
            line([j, 0, i], [j, 0, i + 1], eye, fill="lightgray")
    for axis, (name, color) in enumerate([("X", "red"), ("Y", "green"), ("Z", "blue")]):
        for i in range(-5, 5):
            a = [0, 0, 0]
            b = [0, 0, 0]
            a[axis] = i
            b[axis] = i + 1
            line(a, b, eye, fill=color)
            if i + 1 != 0:
                label(b, eye, str(i + 1))
        end = [0, 0, 0]
        end[axis] = 5.6
        label(end, eye, name)


def matrix_text(planes):
    result = ""
    for start in range(0, len(planes), 6):
        part = planes[start:start + 6]
        result += "   " + "".join(f"{start + i + 1:>9}" for i in range(len(part))) + "\n"
        for r, name in enumerate("abcd"):
            result += f"{name}  " + "".join(f"{p[r] + 0:9.2f}" for p in part) + "\n"
    return result


def build(event=None):
    try:
        v, f = get_data()
        eye = [float(e.get()) for e in entries]
        output.delete("1.0", tk.END)
        for name, method in METHODS:
            planes, signs = body_matrix(v, f, method)
            output.insert(tk.END, name + "\n[S]·[V] до проверки знаков:\n")
            output.insert(tk.END, " ".join(f"{x:.2f}" for x in signs) + "\n")
            output.insert(tk.END, "Матрица тела [V]:\n" + matrix_text(planes) + "\n")
        values = [dot(eye + [1], p) for p in planes]
        front = [i for i, x in enumerate(values) if x < -1e-9]
        output.insert(tk.END, "Проверка граней [E]·[V]:\n")
        for i, x in enumerate(values):
            state = "лицевая" if i in front else "нелицевая"
            output.insert(tk.END, f"грань {i + 1}: {x:.2f} - {state}\n")
        canvas.delete("all")
        draw_axes(eye)
        for i in front:
            points = [project(v[j - 1], eye) for j in f[i]]
            if all(points):
                canvas.create_polygon(points, fill="white", outline="black", width=2)
    except (ValueError, ZeroDivisionError, IndexError):
        messagebox.showerror("Ошибка", "Проверьте введённые данные")


root = tk.Tk()
root.title("ЛР 14 вариант 6")

panel = tk.Frame(root)
panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

shape = tk.StringVar(value="cube")
for title, value in [("Куб", "cube"), ("Шар", "sphere"), ("Произвольный объект", "custom")]:
    tk.Radiobutton(panel, text=title, variable=shape, value=value, command=choose).pack(anchor="w")

tk.Label(panel, text="Вершины (v) и грани (f):").pack(anchor="w")
text = tk.Text(panel, width=34, height=14)
text.pack()

frame = tk.Frame(panel)
frame.pack(pady=5)
tk.Label(frame, text="Наблюдатель:").pack(side=tk.LEFT)
entries = []
for name, value in [("x", "6"), ("y", "5"), ("z", "8")]:
    tk.Label(frame, text=name).pack(side=tk.LEFT)
    entry = tk.Entry(frame, width=4)
    entry.insert(0, value)
    entry.pack(side=tk.LEFT)
    entries.append(entry)

scale = tk.Scale(panel, from_=20, to=120, orient=tk.HORIZONTAL, label="Масштаб", length=270)
scale.set(55)
scale.config(command=build)
scale.pack()

tk.Button(panel, text="Построить", command=build).pack(pady=5)

canvas = tk.Canvas(root, width=W, height=H, bg="white")
canvas.pack(side=tk.TOP, padx=5, pady=5)

output = tk.Text(root, width=86, height=12)
output.pack(padx=5, pady=5)

choose()
root.mainloop()
