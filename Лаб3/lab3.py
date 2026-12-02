"""Лабораторная работа 3. Дифракция электронов на кристаллических структурах.

Упражнение 2: проверка формулы де Бройля по радиусам колец при разных напряжениях.
Упражнение 3: межплоскостные расстояния и индексы Миллера железа.
Радиусы колец измерены в программе «Дифракция электронов» (образец Fe, масштаб x4)
по линейке на экране, в мм.
"""
import itertools
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "plots")
os.makedirs(OUT, exist_ok=True)

# Константы из задания
H = 6.63e-34       # постоянная Планка, Дж·с
C = 2.998e8        # скорость света, м/с
E = 1.602e-19      # заряд электрона, Кл
M = 0.911e-30      # масса электрона, кг
L_MM = 757.0       # постоянная «виртуального электронографа», мм
A_FE = 0.287       # ребро кубической ячейки железа, нм
DR = 0.5           # погрешность измерения радиуса, мм (кольцо толщиной ~1 мм)

# Измеренные радиусы колец железа, мм, масштаб x4. Ключ — напряжение в кВ,
# значения — радиусы колец 1..7 от центра.
RADII = {
    30:  [26.6, 37.6, 45.4, 52.8, 57.7, 69.3, 78.4],
    37:  [24.0, 33.9, 40.9, 47.6, 52.1, 62.5, 70.7],
    47:  [21.3, 30.0, 36.3, 42.2, 46.1, 55.4, 62.7],
    61:  [18.6, 26.3, 31.8, 37.0, 40.5, 48.6, 54.9],
    83:  [16.0, 22.5, 27.3, 31.7, 34.7, 41.6, 47.1],
    120: [13.3, 18.8, 22.7, 26.4, 28.9, 34.6, 39.2],
}
ORDER = [1, 1, 1, 2, 1]   # порядок дифракции колец 1..5 (кольцо 4 — второй порядок)

# Задание 1, п.3: «Одиночный пуск», алюминий, шаг 100. Из таблицы программы:
# k0, K1/K0, K2/K0 и K — число электронов во всех кольцах
# (у алюминия программа пишет K в столбец «K6/K0»).
SINGLE_RUN = [
    (100, .09, .06, 28), (200, .095, .07, 64), (300, .087, .073, 93), (400, .09, .085, 128),
    (500, .09, .074, 156), (600, .092, .073, 185), (700, .103, .076, 223), (800, .106, .077, 257),
    (900, .102, .073, 288), (1000, .102, .074, 319), (1100, .101, .079, 350), (1200, .098, .081, 376),
    (1300, .097, .078, 399), (1400, .099, .076, 427), (1500, .098, .078, 463), (1600, .1, .077, 490),
    (1700, .101, .079, 531), (1800, .101, .079, 558), (1900, .099, .077, 583), (2000, .099, .077, 621),
    (2100, .1, .075, 650), (2200, .097, .075, 687), (2300, .098, .075, 724), (2400, .098, .075, 757),
    (2500, .099, .078, 800), (2600, .098, .08, 834), (2700, .098, .078, 860), (2800, .098, .078, 890),
    (2900, .096, .077, 908), (3000, .096, .078, 936), (3100, .097, .077, 969),
]


def wavelength(v_kv):
    """Длина волны де Бройля, нм, точная формула (10) с поправкой теории относительности."""
    v = v_kv * 1e3
    return H / math.sqrt(2 * M * E * v * (1 + E * v / (2 * M * C**2))) * 1e9


def fit_through_zero(x, y):
    k = (x * y).sum() / (x * x).sum()
    dk = math.sqrt(((y - k * x) ** 2).sum() / (len(x) - 1) / (x * x).sum())
    return k, dk


def miller(s):
    """Все тройки h ≥ k ≥ l ≥ 0 с суммой квадратов s."""
    top = int(math.isqrt(s))
    return [t for t in itertools.product(range(top, -1, -1), repeat=3)
            if t[0] >= t[1] >= t[2] and sum(i * i for i in t) == s]


C1 = H / math.sqrt(2 * M * E * 1e3) * 1e9    # нм·кВ^½, λ = C1 / √(V(1 + C2·V)), V в кВ
C2 = E * 1e3 / (2 * M * C**2)                  # кВ⁻¹


def exercise1():
    k0 = np.array([row[0] for row in SINGLE_RUN])
    total = np.array([row[3] for row in SINGLE_RUN])
    fig, ax = plt.subplots(figsize=(8, 5))
    print("Упражнение 1, п.3: kn/k")
    for ring, color in ((1, "#2a78d6"), (2, "#eb6834")):
        share = np.array([row[ring] for row in SINGLE_RUN]) * k0 / total   # kn/k = (kn/k0)·k0/k
        print(f" кольцо {ring}: " + " ".join(f"{s:.3f}" for s in share))
        ax.plot(k0, share, "o-", ms=4, color=color, label=f"k{ring}/k")
    ax.set(title="Доля электронов в кольце от числа выпущенных электронов",
           xlabel="k₀", ylabel="kₙ/k", ylim=(0, None))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ex1_kn_k.png"), dpi=200)
    plt.close(fig)


def exercise2():
    volts = np.array(sorted(RADII))
    x = 1 / np.sqrt(volts * (1 + C2 * volts))
    assert np.allclose(C1 * x, [wavelength(v) for v in volts])   # та же λ, что по точной формуле
    print(f"\nУпражнение 2, C1 = {C1:.4f} нм·кВ^½, C2 = {C2:.3e} кВ⁻¹")
    print(" V, кВ   1/√(V(1+C2V))   λ, нм     R2, мм   R3, мм")
    for v, xi in zip(volts, x):
        print(f" {v:4d}   {xi:.4f}          {C1 * xi:.5f}   {RADII[v][1]:6.1f}   {RADII[v][2]:6.1f}")
    fig, ax = plt.subplots(figsize=(8, 5))
    xx = np.linspace(0, x.max() * 1.08, 50)
    fits = {}
    for ring, color in ((2, "#2a78d6"), (3, "#eb6834")):
        r = np.array([RADII[v][ring - 1] for v in volts])
        k, dk = fit_through_zero(x, r)
        corr = np.corrcoef(x, r)[0, 1]
        d = L_MM * C1 / k   # из R = λL/d = C1·x·L/d, порядок n = 1
        fits[ring] = (k, dk, corr, d)
        print(f" кольцо {ring}: R = k·x, k = {k:.1f} ± {dk:.1f} мм·кВ^½, r = {corr:.5f}, d = L·C1/k = {d:.4f} нм")
        ax.errorbar(x, r, yerr=DR, fmt="o", ms=7, capsize=4, color=color, label=f"кольцо {ring}, измерения")
        ax.plot(xx, k * xx, color=color, lw=1.8, label=f"кольцо {ring}: R = {k:.0f}·x")
    ax.set(title="Зависимость радиуса кольца от 1/√(V(1+C₂V))",
           xlabel="x = 1/√(V(1+C₂V)), кВ^-½", ylabel="R, мм", xlim=(0, None), ylim=(0, None))
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ex2_R_x.png"), dpi=200)
    plt.close(fig)
    return fits


def exercise3():
    v = 30
    lam = wavelength(v)
    print(f"\nУпражнение 3, V = {v} кВ, λ = {lam:.5f} нм")
    print(" №   R, мм   n   d, нм            (a/d)²   ≈   hkl")
    rows = []
    for i, (r, n) in enumerate(zip(RADII[v][:5], ORDER), start=1):
        d = n * lam * L_MM / r
        dd = d * DR / r
        s = (A_FE / d) ** 2
        s_int = round(s)
        hkl = miller(s_int)
        rows.append((i, r, n, d, dd, s, s_int, hkl))
        print(f" {i}   {r:5.1f}   {n}   {d:.4f} ± {dd:.4f}   {s:5.2f}   {s_int:2d}   {hkl}")
    return rows


if __name__ == "__main__":
    exercise1()
    exercise2()
    exercise3()
