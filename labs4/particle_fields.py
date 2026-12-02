"""
Моделирование движения заряженной частицы в электрических и магнитных полях.

Уравнение движения (нерелятивистское):
    m dv/dt = q (E(r) + v x B(r))

Случаи:
    1. Однородное электрическое поле
    2. Однородное магнитное поле
    3. Однородное электромагнитное поле (E перпендикулярно B -> циклоида)
    4. Неоднородное электрическое поле (кулоновское поле неподвижного заряда)
    5. Неоднородное магнитное поле (магнитная бутылка / "зеркало")

Для каждого случая строится траектория (3D и проекции) и характеристики:
скорость, кинетическая энергия, сохраняющиеся величины.
Графики сохраняются в PNG рядом со скриптом.

Зависимости: numpy, scipy, matplotlib
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# ----------------------------- константы ---------------------------------
E_CH = 1.602176634e-19      # элементарный заряд, Кл
M_E = 9.1093837e-31         # масса электрона, кг
K_COUL = 8.9875517923e9     # постоянная Кулона, Н*м^2/Кл^2

# Частица: электрон (можно поменять на протон: q=+E_CH, m=1.6726e-27)
Q = -E_CH
M = M_E


# ----------------------------- ядро расчёта ------------------------------
def simulate(E_field, B_field, r0, v0, t_end, max_step, q=Q, m=M):
    """Численно решает m dv/dt = q(E + v x B). Возвращает объект solve_ivp."""
    def rhs(t, y):
        r, v = y[:3], y[3:]
        a = (q / m) * (E_field(r) + np.cross(v, B_field(r)))
        return np.concatenate([v, a])

    y0 = np.concatenate([r0, v0])
    return solve_ivp(rhs, (0.0, t_end), y0, method="DOP853",
                     rtol=1e-10, atol=1e-14, max_step=max_step)


FIELD_STYLE = (("E", "tab:red"), ("B", "tab:blue"))


def _grid(lo, hi, n=5, shift=0.0):
    """n точек внутри [lo, hi] с отступом от краёв; shift сдвигает сетку на долю шага."""
    step = (hi - lo) / n
    return lo + step * (np.arange(n) + 0.5 + shift)


def _span(v):
    pad = 0.1 * np.ptp(v) or 1e-3           # у плоской траектории размах по оси бывает нулевой
    return v.min() - pad, v.max() + pad


def draw_field_2d(ax, fields, pts, i, j):
    """Направление полей в проекции на оси i, j: стрелки в плоскости, ⊙/⊗ поперёк неё."""
    k = 3 - i - j                           # третья ось, вдоль неё берём середину траектории
    normal = np.cross(np.eye(3)[i], np.eye(3)[j])   # направление «на нас»
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    both = all(f is not None for f in fields)
    for n_field, ((name, color), f) in enumerate(zip(FIELD_STYLE, fields)):
        if f is None:
            continue
        shift = 0.5 * n_field if both else 0.0      # B на полшага от E, чтобы значки не накладывались
        a_s, b_s, u, v, dots = [], [], [], [], {1: [], -1: []}
        for a in _grid(*xlim, shift=shift - 0.25 * both):
            for b in _grid(*ylim, shift=shift - 0.25 * both):
                r = np.zeros(3); r[i], r[j], r[k] = a, b, pts[k].mean()
                F = f(r)
                full = np.linalg.norm(F)
                if full == 0:
                    continue
                inplane = np.hypot(F[i], F[j])
                if inplane > 0.2 * full:
                    a_s.append(a); b_s.append(b); u.append(F[i] / inplane); v.append(F[j] / inplane)
                else:
                    dots[1 if F @ normal > 0 else -1].append((a, b))
        if a_s:
            ax.quiver(a_s, b_s, u, v, color=color, alpha=0.6, pivot="middle", width=0.006, label=name)
        for sign, marker in ((1, r"$\odot$"), (-1, r"$\otimes$")):
            if dots[sign]:
                pa, pb = zip(*dots[sign])
                ax.scatter(pa, pb, marker=marker, s=120, c=color, alpha=0.6, label=name if not a_s else None)
    ax.set_xlim(xlim); ax.set_ylim(ylim)
    ax.legend(loc="upper right", fontsize=8)


def draw_field_3d(ax, fields, pts):
    spans = [_span(p) for p in pts]
    sizes = np.array([hi - lo for lo, hi in spans])
    for (name, color), f in zip(FIELD_STYLE, fields):
        if f is None:
            continue
        P, V = [], []
        for a in _grid(*spans[0], 3):
            for b in _grid(*spans[1], 3):
                for c in _grid(*spans[2], 3):
                    F = f(np.array([a, b, c]))
                    if np.linalg.norm(F) > 0:
                        P.append((a, b, c)); V.append(0.25 * sizes * F / np.linalg.norm(F))  # длина под размах каждой оси
        if P:
            P, V = np.array(P), np.array(V)
            ax.quiver(*P.T, *V.T, color=color, alpha=0.5, label=name)


def plot_results(sol, title, fname, potential=None, q=Q, m=M, E_field=None, B_field=None):
    """Траектория + характеристики движения. Если переданы поля, на траектории видно их направление."""
    t = sol.t
    x, y, z = sol.y[:3]
    vx, vy, vz = sol.y[3:]
    speed = np.sqrt(vx**2 + vy**2 + vz**2)
    kin = 0.5 * m * speed**2
    fields = (E_field, B_field)

    fig = plt.figure(figsize=(14, 9))
    fig.suptitle(title, fontsize=14)

    ax1 = fig.add_subplot(2, 3, 1, projection="3d")
    ax1.plot(x, y, z, lw=0.8)
    draw_field_3d(ax1, fields, sol.y[:3])
    ax1.scatter(x[0], y[0], z[0], c="g", label="старт")
    ax1.scatter(x[-1], y[-1], z[-1], c="r", label="финиш")
    ax1.set_xlabel("x, м"); ax1.set_ylabel("y, м"); ax1.set_zlabel("z, м")
    ax1.set_title("Траектория 3D"); ax1.legend(fontsize=8)

    ax2 = fig.add_subplot(2, 3, 2)
    ax2.plot(x, y, lw=0.8)
    ax2.set_aspect("equal", "datalim"); ax2.apply_aspect()   # сначала итоговые границы, потом сетка стрелок
    draw_field_2d(ax2, fields, sol.y[:3], 0, 1)
    ax2.set_xlabel("x, м"); ax2.set_ylabel("y, м")
    ax2.set_title("Проекция XY"); ax2.grid()

    ax3 = fig.add_subplot(2, 3, 3)
    ax3.plot(x, z, lw=0.8)
    ax3.set_xlim(_span(x)); ax3.set_ylim(_span(z))
    draw_field_2d(ax3, fields, sol.y[:3], 0, 2)
    ax3.set_xlabel("x, м"); ax3.set_ylabel("z, м")
    ax3.set_title("Проекция XZ"); ax3.grid()

    ax4 = fig.add_subplot(2, 3, 4)
    ax4.plot(t, vx, label="vx"); ax4.plot(t, vy, label="vy")
    ax4.plot(t, vz, label="vz"); ax4.plot(t, speed, "k--", label="|v|")
    ax4.set_xlabel("t, с"); ax4.set_ylabel("v, м/с")
    ax4.set_title("Скорость"); ax4.legend(); ax4.grid()

    ax5 = fig.add_subplot(2, 3, 5)
    ax5.plot(t, kin / E_CH, label="K")
    ax5.set_xlabel("t, с"); ax5.set_ylabel("K, эВ")
    ax5.set_title("Кинетическая энергия"); ax5.grid()

    ax6 = fig.add_subplot(2, 3, 6)
    if potential is None:
        # чисто магнитное поле: проверяем постоянство |v|
        ax6.plot(t, (speed - speed[0]) / speed[0])
        ax6.set_ylabel("(|v| - |v0|) / |v0|")
        ax6.set_title("Проверка: сохранение |v|")
    else:
        # электрическое поле: сохраняется K + q*phi
        pts = sol.y[:3].T
        phi = np.array([potential(p) for p in pts])
        tot = kin + q * phi
        ax6.plot(t, (tot - tot[0]) / np.max(np.abs(tot)))
        ax6.set_ylabel("(W - W0) / max|W|")
        ax6.set_title("Проверка: сохранение K + q*phi")
    ax6.set_xlabel("t, с"); ax6.grid()

    fig.tight_layout()
    fig.savefig(fname, dpi=130)
    print(f"  график сохранён: {fname}")


# ----------------------------- нулевые поля ------------------------------
def zero(r):
    return np.zeros(3)


# ===================== 1. Однородное электрическое поле ===================
def case1():
    print("1. Однородное электрическое поле")
    E0 = np.array([0.0, 1e3, 0.0])            # В/м, константа

    sol = simulate(lambda r: E0, zero,
                   r0=np.zeros(3), v0=np.array([1e6, 0.0, 0.0]),
                   t_end=2e-8, max_step=1e-10)
    a = Q * E0 / M
    print(f"  ускорение a = {a} м/с^2 (теория: парабола y = a_y x^2 / (2 v0^2))")
    plot_results(sol, "1. Однородное электрическое поле", "case1_uniform_E.png",
                 potential=lambda p: -E0 @ p, E_field=lambda r: E0)
    return sol


# ===================== 2. Однородное магнитное поле =======================
def case2():
    print("2. Однородное магнитное поле")
    B0 = np.array([0.0, 0.0, 1e-3])           # Тл, константа
    v0 = np.array([1e6, 0.0, 5e5])

    omega = abs(Q) * B0[2] / M
    T = 2 * np.pi / omega
    R = M * v0[0] / (abs(Q) * B0[2])
    h = v0[2] * T
    print(f"  теория: omega={omega:.3e} рад/с, T={T:.3e} с, R={R:.3e} м, шаг={h:.3e} м")

    sol = simulate(zero, lambda r: B0, np.zeros(3), v0,
                   t_end=4 * T, max_step=T / 200)
    plot_results(sol, "2. Однородное магнитное поле (винтовая линия)",
                 "case2_uniform_B.png", B_field=lambda r: B0)
    return sol


# ===================== 3. Однородное E + B (скрещенные) ===================
def case3():
    print("3. Однородное электромагнитное поле (E ⟂ B)")
    E0 = np.array([0.0, 1e3, 0.0])            # В/м
    B0 = np.array([0.0, 0.0, 1e-3])           # Тл
    v_drift = np.cross(E0, B0) / (B0 @ B0)    # E x B / B^2
    print(f"  теория: дрейфовая скорость = {v_drift} м/с (|E|/|B| = "
          f"{np.linalg.norm(E0)/np.linalg.norm(B0):.3e})")

    T = 2 * np.pi * M / (abs(Q) * B0[2])
    sol = simulate(lambda r: E0, lambda r: B0, np.zeros(3), np.zeros(3),
                   t_end=5 * T, max_step=T / 200)
    vx_mean = (sol.y[0][-1] - sol.y[0][0]) / (sol.t[-1] - sol.t[0])  # целое число периодов
    print(f"  численно: средняя vx = {vx_mean:.3e} м/с")
    plot_results(sol, "3. Скрещенные E и B (циклоида)", "case3_crossed_EB.png",
                 potential=lambda p: -E0 @ p, E_field=lambda r: E0, B_field=lambda r: B0)
    return sol


# ===================== 4. Неоднородное электрическое поле =================
def case4():
    print("4. Неоднородное электрическое поле (кулоновское)")
    # Неподвижный положительный заряд Q_src в начале координат.
    # Подобрано так, чтобы круговая скорость на r0 = 1 см равна 1e6 м/с.
    r0 = 1e-2
    v_circ = 1e6
    KQ = v_circ**2 * r0 * M / E_CH            # K_COUL * Q_src, В*м
    eps = 1e-4                                # сглаживание у нуля

    def E_field(r):
        d = np.sqrt(r @ r + eps**2)
        return KQ * r / d**3

    def phi(r):
        return KQ / np.sqrt(r @ r + eps**2)

    # скорость меньше круговой -> эллиптическая (розеточная) орбита
    sol = simulate(E_field, zero,
                   r0=np.array([r0, 0.0, 0.0]),
                   v0=np.array([0.0, 0.7 * v_circ, 2e5]),
                   t_end=6e-7, max_step=5e-10)
    plot_results(sol, "4. Неоднородное электрическое поле E ~ r/r^3",
                 "case4_nonuniform_E.png", potential=phi, E_field=E_field)
    return sol


# ===================== 5. Неоднородное магнитное поле =====================
def case5():
    print("5. Неоднородное магнитное поле (магнитная бутылка)")
    B0, L = 1e-3, 0.05

    def B_field(r):
        x, y, z = r
        Bz = B0 * (1 + (z / L) ** 2)
        # Br = -(r/2) dBz/dz  -> выполняется div B = 0
        fac = -B0 * z / L**2
        return np.array([fac * x, fac * y, Bz])

    v0 = np.array([1e6, 0.0, 3e5])
    z_mirror = L * np.sqrt(np.dot(v0, v0) / v0[0] ** 2 - 1)
    print(f"  теория: точка отражения |z| ≈ {z_mirror:.3e} м")

    T0 = 2 * np.pi * M / (abs(Q) * B0)
    sol = simulate(zero, B_field, np.zeros(3), v0,
                   t_end=40 * T0, max_step=T0 / 100)
    print(f"  численно: max |z| = {np.max(np.abs(sol.y[2])):.3e} м")
    plot_results(sol, "5. Неоднородное магнитное поле (магнитное зеркало)",
                 "case5_nonuniform_B.png", B_field=B_field)
    return sol


# ----------------------------- запуск ------------------------------------
if __name__ == "__main__":
    for case in (case1, case2, case3, case4, case5):
        case()
    plt.show()
