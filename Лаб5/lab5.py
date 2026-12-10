"""Лабораторная работа 5. Волновые свойства света: интерференция и дифракция.

Все графики строятся по формулам из методички, λ = 550 нм, I0 = 1.
Остальные параметры подобраны так, чтобы картина хорошо наблюдалась.
"""
import os

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
from scipy.special import j1

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "plots")
os.makedirs(OUT, exist_ok=True)

LAM = 550e-9   # длина волны, м
I0 = 1.0

plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200, "axes.grid": True, "grid.alpha": 0.3})


FORMULAS = {
    "task1_two_waves.png": "I = I₁ + I₂ + 2√(I₁I₂)·cos Δφ,   Δφ = 2πd·r/(λL);   V = (Imax − Imin)/(Imax + Imin),   Δx = λL/d",
    "task2_two_sources.png": "I = 4I₀·cos²(πd·sinθ/λ);   максимумы при d·sinθ = nλ  (Δφ = 2πn)",
    "task3_thin_film.png": "I = 2I₀(1 + cos Δφ),   Δφ = 4πnt·cosθ/λ + π",
    "task4_malus.png": "I = I₀·cos²α",
    "task5_1_slit.png": "I = I₀(sinβ/β)²,   β = πa·sinθ/λ;   минимумы при a·sinθ = mλ",
    "task5_2_airy.png": "I = I₀[2J₁(x)/x]²,   x = 2πRr/(λD);   первое тёмное кольцо r₁ = 0,61λD/R",
    "task5_3_two_slits.png": "I = I₀(sinβ/β)²·cos²δ,   β = πa·sinθ/λ,   δ = πd·sinθ/λ",
    "task5_4_grating.png": "I = I₀[sin(Nβ)/sinβ]²,   β = πd·sinθ/λ;   главные максимумы при d·sinθ = mλ",
}
FIGS = []   # (рисунок, формула) для общего PDF


def save(fig, name, header):
    fig.suptitle(header, fontsize=10, fontweight="bold", wrap=True)   # номер задания и что требовалось по условию
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name))
    FIGS.append((fig, FORMULAS[name]))   # окно не закрываем, все графики покажем в конце


def maxima(x, y):
    """Положения локальных максимумов (по точкам сетки)."""
    i = np.where((y[1:-1] > y[:-2]) & (y[1:-1] >= y[2:]))[0] + 1
    return x[i]


# ---------------- Задание 1. Две волны разной интенсивности ----------------
def task1():
    d, L = 0.5e-3, 1.0                       # расстояние между источниками и до экрана, м
    r = np.linspace(-3e-3, 3e-3, 60001)      # координата на экране, м
    dphi = 2 * np.pi * d * r / (LAM * L)
    cases = [("а)", 1.0, 1.0), ("б)", 1.0, 0.25), ("в)", 1.0, 0.01)]
    fig, axes = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
    print("Задание 1: d = 0,5 мм, L = 1 м")
    rows = []
    for ax, (name, i1, i2) in zip(axes, cases):
        intensity = i1 + i2 + 2 * np.sqrt(i1 * i2) * np.cos(dphi)
        v_num = (intensity.max() - intensity.min()) / (intensity.max() + intensity.min())
        v_th = 2 * np.sqrt(i1 * i2) / (i1 + i2)
        width = np.mean(np.diff(maxima(r, intensity)))
        rows.append((name, i1, i2, intensity.max(), intensity.min(), v_num, v_th, width))
        print(f" {name}: Imax={intensity.max():.4f} Imin={intensity.min():.4f} V={v_num:.4f} "
              f"(теория {v_th:.4f}, погрешность {abs(v_num - v_th) / v_th * 100:.2e} %), Δx={width * 1e3:.4f} мм")
        ax.plot(r * 1e3, intensity)
        ax.set(title=f"{name} I₁ = {i1:g}, I₂ = {i2:g}", ylabel="I", ylim=(0, 4.2))
    axes[-1].set_xlabel("r, мм")
    save(fig, "task1_two_waves.png",
         "Задание 1. Построить ИК I = f(r) для волн: а) равных интенсивностей, б) I₁ > I₂, в) I₁ >> I₂")
    print(f" теория Δx = λL/d = {LAM * L / d * 1e3:.3f} мм")
    for lam in (400e-9, 550e-9, 700e-9):
        print(f"  λ = {lam * 1e9:.0f} нм: Δx = {lam * L / d * 1e3:.2f} мм")
    assert abs(rows[0][5] - 1) < 1e-6 and abs(rows[1][7] - LAM * L / d) < 1e-6
    return rows


# ---------------- Задание 2. Два когерентных источника ----------------
def task2():
    d = 2e-6
    theta = np.radians(np.linspace(-90, 90, 20001))
    intensity = 4 * I0 * np.cos(np.pi * d * np.sin(theta) / LAM) ** 2
    n = np.arange(-int(d / LAM), int(d / LAM) + 1)
    theta_n = np.degrees(np.arcsin(n * LAM / d))   # Δφ = 2πn  ⇔  d·sinθ = nλ
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(np.degrees(theta), intensity, label="I(θ)")
    ax.plot(theta_n, np.full_like(theta_n, 4 * I0), "o", label="Δφ = 2πn")
    ax.set(xlabel="θ, градусы", ylabel="I", title="Два когерентных источника, d = 2 мкм")
    ax.legend()
    save(fig, "task2_two_sources.png",
         "Задание 2. Построить I = f(θ) для двух когерентных источников при углах, где Δφ = 2πn")
    print("\nЗадание 2: d = 2 мкм, максимумы при θ =", ", ".join(f"{t:.1f}°" for t in theta_n))
    return theta_n


# ---------------- Задание 3. Тонкая плёнка ----------------
def film(n, t, theta):
    # две отражённые волны примерно равной амплитуды; один из лучей теряет полволны при отражении
    dphi = 4 * np.pi * n * t * np.cos(theta) / LAM + np.pi
    return 2 * I0 * (1 + np.cos(dphi))


def task3():
    t = 3e-6
    fig, axes = plt.subplots(2, 1, figsize=(8, 7))
    for ax, n in zip(axes, (1.5, 0.8)):
        # угол преломления в плёнке: при падении из воздуха sinθ = sin(i)/n
        theta_max = np.arcsin(min(1, 1 / n))
        theta = np.linspace(0, theta_max, 4000)
        intensity = film(n, t, theta)
        mx = np.degrees(maxima(theta, intensity))
        print(f"\nЗадание 3: n = {n}, t = 3 мкм, θ от 0 до {np.degrees(theta_max):.1f}°, "
              f"максимумы при θ = " + ", ".join(f"{m:.1f}°" for m in mx))
        ax.plot(np.degrees(theta), intensity)
        ax.set(xlabel="угол преломления θ, градусы", ylabel="I", title=f"Тонкая плёнка, n = {n}, t = 3 мкм")
    save(fig, "task3_thin_film.png",
         "Задание 3. Интерференция при отражении от тонкой плёнки в зависимости от угла преломления: n = 1,5 и n меньше, чем у воздуха")


# ---------------- Задание 4. Закон Малюса ----------------
def task4():
    alpha = np.radians(np.arange(0, 361, 10))
    e = np.array([1.0, 0.0])                         # амплитуда света после поляризатора, I0 = |e|² = 1
    axis = np.stack([np.cos(alpha), np.sin(alpha)], axis=1)   # направление оси анализатора
    model = (axis @ e) ** 2                           # через анализатор проходит проекция поля на его ось
    a_line = np.radians(np.linspace(0, 360, 721))
    law = I0 * np.cos(a_line) ** 2
    assert np.allclose(model, I0 * np.cos(alpha) ** 2)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(np.degrees(alpha), model, "o", label="модель (проекция поля на ось анализатора)")
    ax.plot(np.degrees(a_line), law, label="закон Малюса I = I₀cos²α")
    ax.set(xlabel="α, градусы", ylabel="I", title="Закон Малюса")
    ax.legend(loc="upper center")
    save(fig, "task4_malus.png",
         "Задание 4. Построить зависимость интенсивности от угла поворота анализатора и сравнить с законом Малюса")


# ---------------- Задание 5. Дифракция ----------------
def sinc2(beta):
    return np.sinc(beta / np.pi) ** 2                # (sinβ/β)², при β = 0 равно 1


def task5_1():
    a = 5e-6
    theta = np.radians(np.linspace(-40, 40, 20001))
    intensity = I0 * sinc2(np.pi * a * np.sin(theta) / LAM)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(np.degrees(theta), intensity)
    ax.set(xlabel="θ, градусы", ylabel="I", title="Дифракция Фраунгофера на одиночной щели, a = 5 мкм")
    save(fig, "task5_1_slit.png",
         "Задание 5.1. Модель дифракции на одиночной щели, оценить порядки величин")
    m1 = np.degrees(np.arcsin(LAM / a))
    print(f"\nЗадание 5.1: a = 5 мкм, первый минимум θ = {m1:.2f}°")
    for aa in (0.5e-6, 5e-6, 50e-6, 500e-6):
        s = LAM / aa
        print(f"  a = {aa * 1e6:g} мкм: sinθ1 = {s:.4f} -> " + (f"θ1 = {np.degrees(np.arcsin(s)):.3f}°" if s <= 1 else "минимумов нет"))


def task5_2():
    radius, dist = 0.1e-3, 1.0
    r = np.linspace(1e-9, 10e-3, 20001)
    x = 2 * np.pi / LAM * radius * r / dist
    intensity = I0 * (2 * j1(x) / x) ** 2
    zero = r[np.argmax(np.diff(np.sign(np.diff(intensity))) > 0) + 1]   # первый минимум
    print(f"\nЗадание 5.2: R = 0,1 мм, D = 1 м, первое тёмное кольцо r1 = {zero * 1e3:.3f} мм, "
          f"0,61λD/R = {0.61 * LAM * dist / radius * 1e3:.3f} мм, 1,22λD/R = {1.22 * LAM * dist / radius * 1e3:.3f} мм")
    assert abs(zero - 0.61 * LAM * dist / radius) < 0.01e-3
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(r * 1e3, intensity)
    ax.set(xlabel="r, мм", ylabel="I", title="Дифракция на круглом отверстии (пятно Эйри), R = 0,1 мм, D = 1 м")
    save(fig, "task5_2_airy.png",
         "Задание 5.2. Модель дифракции на круглом отверстии I = f(r)")


def task5_3():
    a = 5e-6
    theta = np.radians(np.linspace(-15, 15, 30001))
    beta = np.pi * a * np.sin(theta) / LAM
    fig, axes = plt.subplots(3, 1, figsize=(8, 9), sharex=True)
    print("\nЗадание 5.3: a = 5 мкм")
    for ax, d in zip(axes, (10e-6, 20e-6, 40e-6)):
        delta = np.pi * d * np.sin(theta) / LAM
        intensity = I0 * sinc2(beta) * np.cos(delta) ** 2
        ax.plot(np.degrees(theta), sinc2(beta), "--", lw=1, label="одна щель")
        ax.plot(np.degrees(theta), intensity, label="две щели")
        ax.set(ylabel="I", title=f"Две щели, a = 5 мкм, d = {d * 1e6:g} мкм")
        ax.legend(loc="upper right")
        n_in = 2 * int(d / a) - 1
        print(f"  d = {d * 1e6:g} мкм: полосы через {np.degrees(LAM / d):.2f}°, в центральном максимуме ~{n_in} полос")
    axes[-1].set_xlabel("θ, градусы")
    save(fig, "task5_3_two_slits.png",
         "Задание 5.3. Дифракция на двух щелях: как меняется картина при изменении расстояния между щелями")


def task5_4():
    d, n_slits = 2e-6, 10
    theta = np.radians(np.linspace(-60, 60, 60001))
    beta = np.pi * d * np.sin(theta) / LAM
    with np.errstate(invalid="ignore", divide="ignore"):
        intensity = I0 * (np.sin(n_slits * beta) / np.sin(beta)) ** 2
    intensity = np.where(np.isfinite(intensity), intensity, n_slits ** 2)   # в главных максимумах предел N²
    m = np.arange(-3, 4)
    theta_m = np.degrees(np.arcsin(m * LAM / d))
    mx = np.degrees(maxima(theta, intensity))
    mx = mx[np.interp(mx, np.degrees(theta), intensity) > 0.5 * n_slits ** 2]
    print(f"\nЗадание 5.4: N = {n_slits}, d = 2 мкм, главные максимумы по формуле: "
          + ", ".join(f"{t:.1f}°" for t in theta_m) + "; по графику: " + ", ".join(f"{t:.1f}°" for t in mx))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(np.degrees(theta), intensity)
    ax.set(xlabel="θ, градусы", ylabel="I", title=f"Дифракционная решётка, N = {n_slits}, d = 2 мкм")
    save(fig, "task5_4_grating.png",
         "Задание 5.4. Дифракция на решётке с заданным числом щелей и известным периодом")


if __name__ == "__main__":
    task1()
    task2()
    task3()
    task4()
    task5_1()
    task5_2()
    task5_3()
    task5_4()
    with PdfPages(os.path.join(HERE, "Графики_ЛР5.pdf")) as pdf:   # каждый график на своей странице, внизу формула
        for fig, formula in FIGS:
            fig.text(0.5, -0.02, "Формула: " + formula, ha="center", va="top", fontsize=10)
            fig.savefig(pdf, format="pdf", bbox_inches="tight")
    plt.show()
