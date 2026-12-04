"""Лабораторная работа 4. Движение электрона в пяти полях (метод средней точки).
Графики сохраняются в PNG рядом со скриптом."""


# # Смоделировать траекторию и характеристики движения частицы в пяти полях:
# 1. однородное электрическое поле;
# 2. однородное магнитное поле;
# 3. однородное электромагнитное поле;
# 4. неоднородное электрическое поле;
# 5. неоднородное магнитное поле.
# 
# Частицей будет электрон. На заряженную частицу в полях действует сила Лоренца
# 
# $$\vec F = q\left(\vec E + [\vec v \times \vec B]\right), \qquad m\frac{d\vec v}{dt} = \vec F.$$
# 
# Однородные поля задаём константой, неоднородные - функцией координат.
# Интегрирование по времени делаем методом Эйлера.

import numpy as np
import matplotlib.pyplot as plt

e   = 1.602e-19       # элементарный заряд, Кл
m   = 9.109e-31       # масса электрона, кг
c   = 2.998e8         # скорость света, м/с
mu0 = 4*np.pi*1e-7    # магнитная постоянная, Гн/м
q   = -e              # заряд электрона, Кл

plt.rcParams['figure.dpi'] = 100


def vector_product(a, b):
    """Векторное произведение a x b (быстрее, чем np.cross)."""
    return np.array([a[1]*b[2] - a[2]*b[1],
                     a[2]*b[0] - a[0]*b[2],
                     a[0]*b[1] - a[1]*b[0]])


def simulate_trajectory(E_func, B_func, r0, v0, dt, steps, stop=None):
    """Считает движение электрона. E_func(r) и B_func(r) - поля в точке r.
    stop(r) - необязательное условие остановки (например, электрон долетел до анода).
    Возвращает координаты r и скорости v (строка - один момент времени)."""
    r = np.zeros((steps, 3))
    v = np.zeros((steps, 3))
    r[0] = r0
    v[0] = v0

    for i in range(steps - 1):
        # если задано условие остановки и оно выполнилось - заканчиваем расчёт
        if stop is not None and stop(r[i]):
            return r[:i + 1], v[:i + 1]

        # ускорение в начале шага: a = q/m * (E + v x B)
        a = q * (E_func(r[i]) + vector_product(v[i], B_func(r[i]))) / m

        # смотрим, где окажется электрон в середине шага
        v_mid = v[i] + a * dt/2
        r_mid = r[i] + v[i] * dt/2

        # ускорение в середине шага и полный шаг с ним
        a_mid = q * (E_func(r_mid) + vector_product(v_mid, B_func(r_mid))) / m
        v[i+1] = v[i] + a_mid * dt
        r[i+1] = r[i] + v_mid * dt

    return r, v


def get_acceleration(E_func, B_func, r, v):
    """Ускорение электрона во всех точках траектории."""
    return np.array([q * (E_func(r[i]) + vector_product(v[i], B_func(r[i]))) / m
                     for i in range(len(r))])


def field_along(F_func, r):
    """Значение поля во всех точках траектории."""
    return np.array([F_func(p) for p in r])


# если поля нет, возвращает нули
def no_field(r):
    return np.zeros(3)


def draw_fields(ax, fields, scale=1e3, n=6, where=lambda x, y: True):
    """Направление полей на графике xy (оси в мм): стрелка, если поле лежит в плоскости,
    значок точки/креста, если направлено вдоль z. fields - список (функция поля, цвет, имя)."""
    xl, yl = ax.get_xlim(), ax.get_ylim()
    for k, (f, color, name) in enumerate(fields):
        off = 0.3*k if len(fields) > 1 else 0.5          # второе поле сдвигаем, чтобы значки не слипались
        arrows, up, down = [], [], []
        for x in xl[0] + (xl[1] - xl[0])*(np.arange(n) + off + 0.2)/n:
            for y in yl[0] + (yl[1] - yl[0])*(np.arange(n) + off + 0.2)/n:
                if not where(x, y):
                    continue
                F = f(np.array([x/scale, y/scale, 0.0]))
                if np.hypot(F[0], F[1]) > 0.2*np.linalg.norm(F):
                    arrows.append((x, y, F[0], F[1], np.hypot(F[0], F[1])))
                else:
                    (up if F[2] > 0 else down).append((x, y))
        if arrows:
            x, y, u, v, h = np.array(arrows).T
            ax.quiver(x, y, u/h, v/h, color=color, alpha=0.6, pivot='middle', width=0.006, label=name)
        for pts, mark, lab in ((up, r'$\odot$', name + ' (на нас)'), (down, r'$\otimes$', name + ' (от нас)')):
            if pts:
                ax.scatter(*zip(*pts), marker=mark, s=110, c=color, alpha=0.6, label=lab)
    ax.set_xlim(xl); ax.set_ylim(yl)
    ax.legend(fontsize=8, loc='upper right')


# ## Задание 1. Однородное электрическое поле
# 
# Поле $E = 1000$ В/м вдоль оси $y$ задаём константой. Электрон влетает со скоростью
# $v_0 = 10^6$ м/с вдоль $x$. Заряд электрона отрицательный, сила $q\vec E$ направлена
# против поля, то есть вниз. Ожидаемая траектория - парабола:
# 
# $$x = v_0 t, \qquad y = \frac{qEt^2}{2m}.$$

E0 = 1000.0                                    # В/м

# однородное поле - одна и та же константа в любой точке
def E1(r):
    return np.array([0.0, E0, 0.0])

B1 = no_field

dt = 1e-12
r, v = simulate_trajectory(E1, B1, np.zeros(3), np.array([1e6, 0.0, 0.0]), dt, 8000)
t = np.arange(len(r)) * dt

a   = get_acceleration(E1, B1, r, v)       # ускорение
E_p = field_along(E1, r)                   # поле вдоль траектории

# формула из теории
y_th = q*E0/(2*m)*t**2

fig, ax = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)

ax[0, 0].plot(r[:, 0]*1e3, y_th*1e3, 'k--', label='формула')
ax[0, 0].plot(r[:, 0]*1e3, r[:, 1]*1e3, 'tab:blue', label='расчёт')
ax[0, 0].set_xlabel('x, мм'); ax[0, 0].set_ylabel('y, мм')
ax[0, 0].set_title('Траектория'); ax[0, 0].grid(alpha=0.3); ax[0, 0].legend()
draw_fields(ax[0, 0], [(E1, 'tab:red', 'E')])

ax[0, 1].plot(t*1e9, v[:, 0]/1e6, 'tab:green', label='$v_x$')
ax[0, 1].plot(t*1e9, v[:, 1]/1e6, 'tab:red', label='$v_y$')
ax[0, 1].plot(t*1e9, np.linalg.norm(v, axis=1)/1e6, 'tab:blue', label='|v|')
ax[0, 1].set_xlabel('t, нс'); ax[0, 1].set_ylabel('v, $10^6$ м/с')
ax[0, 1].set_title('Скорость'); ax[0, 1].grid(alpha=0.3); ax[0, 1].legend()

ax[1, 0].plot(t*1e9, E_p[:, 1], 'tab:purple')
ax[1, 0].set_ylim(0, 1.5*E0)
ax[1, 0].set_xlabel('t, нс'); ax[1, 0].set_ylabel('$E_y$, В/м')
ax[1, 0].set_title('Электрическое поле вдоль траектории (однородное)'); ax[1, 0].grid(alpha=0.3)

ax[1, 1].plot(t*1e9, a[:, 0]/1e14, 'tab:green', label='$a_x$')
ax[1, 1].plot(t*1e9, a[:, 1]/1e14, 'tab:red', label='$a_y$')
ax[1, 1].set_xlabel('t, нс'); ax[1, 1].set_ylabel('a, $10^{14}$ м/с$^2$')
ax[1, 1].set_title('Ускорение'); ax[1, 1].grid(alpha=0.3); ax[1, 1].legend()
plt.savefig('case1_uniform_E.png', dpi=130)
plt.close()

print('Через %.0f нс: x = %.2f мм, y = %.2f мм' % (t[-1]*1e9, r[-1, 0]*1e3, r[-1, 1]*1e3))
print('v_y: расчёт %.3f, формула %.3f (10^6 м/с)' % (v[-1, 1]/1e6, q*E0/m*t[-1]/1e6))
print('|v| в конце = %.3f * 10^6 м/с' % (np.linalg.norm(v[-1])/1e6))
print('Ускорение a_y = %.3f * 10^14 м/с^2 (теория qE/m = %.3f)' % (a[0, 1]/1e14, q*E0/m/1e14))
print('Максимальное расхождение по y: %.1e мм' % (np.max(np.abs(r[:, 1] - y_th))*1e3))


# ## 2. Однородное магнитное поле
# 
# Поле $B = 1$ мТл вдоль $z$, скорость $v_0 = 10^6$ м/с под углом $\alpha = 60°$ к полю
# (как в задаче 2.23 методички). Скорость раскладываем на вращательную часть
# $v_в = v_0\sin\alpha$ и продольную $v_п = v_0\cos\alpha$.
# Ожидаемая траектория - винтовая линия с радиусом, периодом и шагом:
# 
# $$R = \frac{m v_0 \sin\alpha}{|q|B}, \qquad T = \frac{2\pi m}{|q|B}, \qquad h = v_0\cos\alpha \cdot T.$$
# 
# Для электрона ось винта проходит через точку $(0, R)$, поэтому точное решение:
# $x = R\sin\omega t$, $y = R(1 - \cos\omega t)$, $z = v_п t$, где $\omega = |q|B/m$.

B0 = 1e-3                                      # Тл
alpha = np.deg2rad(60)                         # угол между v0 и полем
v0 = 1e6

def B2(r):
    return np.array([0.0, 0.0, B0])            # поле вдоль z, везде одинаковое

E2 = no_field

# теория
v_rot = v0*np.sin(alpha)                       # скорость поперёк поля
v_par = v0*np.cos(alpha)                       # скорость вдоль поля
w = abs(q)*B0/m
T = 2*np.pi/w
R = v_rot/w
h = v_par*T
print('Теория: R = %.2f мм, T = %.2f нс, шаг h = %.2f мм' % (R*1e3, T*1e9, h*1e3))

# расчёт на 3 оборота
dt = T/2000
r, v = simulate_trajectory(E2, B2, np.zeros(3), np.array([v_rot, 0, v_par]), dt, 6000)
t = np.arange(len(r)) * dt

a   = get_acceleration(E2, B2, r, v)
B_p = field_along(B2, r)

R_num = (r[:, 1].max() - r[:, 1].min())/2                  # радиус - половина размаха по y
cross = np.where(r[:-1, 0]*r[1:, 0] < 0)[0]                 # моменты, когда x проходит через 0
T_num = 2*np.mean(np.diff(t[cross]))                        # между такими моментами полпериода
print('Расчёт: R = %.2f мм, T = %.2f нс, шаг h = %.2f мм' % (R_num*1e3, T_num*1e9, r[-1, 2]/3*1e3))

# формула для проекции на xy (электрон: центр окружности в точке (0, R))
x_th = R*np.sin(w*t)
y_th = R*(1 - np.cos(w*t))

fig = plt.figure(figsize=(11, 8), constrained_layout=True)

ax1 = fig.add_subplot(2, 2, 1, projection='3d')
ax1.plot(r[:, 0]*1e3, r[:, 1]*1e3, r[:, 2]*1e3, 'tab:blue', lw=1)
ax1.set_xlabel('x, мм'); ax1.set_ylabel('y, мм'); ax1.set_zlabel('z, мм')
ax1.set_title('Траектория (винтовая линия)')
zs = np.linspace(r[:, 2].min(), r[:, 2].max(), 4)*1e3   # стрелки B вдоль оси винта
ax1.quiver(np.zeros(4), np.full(4, R*1e3), zs, 0, 0, 3, color='tab:blue', alpha=0.6, label='B')

ax2 = fig.add_subplot(2, 2, 2)
ax2.plot(x_th*1e3, y_th*1e3, 'k--', label='формула')
ax2.plot(r[:, 0]*1e3, r[:, 1]*1e3, 'tab:blue', label='расчёт')
ax2.set_xlabel('x, мм'); ax2.set_ylabel('y, мм')
ax2.set_title('Вид сверху (плоскость xy)')
ax2.set_aspect('equal'); ax2.grid(alpha=0.3); ax2.legend()
draw_fields(ax2, [(B2, 'tab:blue', 'B')])

ax3 = fig.add_subplot(2, 2, 3)
ax3.plot(t*1e9, B_p[:, 2]*1e3, 'tab:purple')
ax3.set_ylim(0, 1.5*B0*1e3)
ax3.set_xlabel('t, нс'); ax3.set_ylabel('$B_z$, мТл')
ax3.set_title('Магнитное поле вдоль траектории (однородное)'); ax3.grid(alpha=0.3)

ax4 = fig.add_subplot(2, 2, 4)
ax4.plot(t*1e9, a[:, 0]/1e14, 'tab:green', label='$a_x$')
ax4.plot(t*1e9, a[:, 1]/1e14, 'tab:red', label='$a_y$')
ax4.plot(t*1e9, a[:, 2]/1e14, 'tab:orange', label='$a_z$')
ax4.plot(t*1e9, np.linalg.norm(a, axis=1)/1e14, 'k--', label='|a|')
ax4.set_xlabel('t, нс'); ax4.set_ylabel('a, $10^{14}$ м/с$^2$')
ax4.set_title('Ускорение'); ax4.grid(alpha=0.3); ax4.legend(fontsize=8)
plt.savefig('case2_uniform_B.png', dpi=130)
plt.close()

print('|v| в начале и в конце: %.4f и %.4f (10^6 м/с)' % (np.linalg.norm(v[0])/1e6, np.linalg.norm(v[-1])/1e6))
print('|a| = %.3f * 10^14 м/с^2 (теория w*v_rot = %.3f)' % (np.linalg.norm(a[0])/1e14, w*v_rot/1e14))


# ## 3. Однородное электромагнитное поле (скрещенные E и B)
# 
# Теперь включим оба однородных поля сразу: $E = 1000$ В/м вдоль $y$, $B = 1$ мТл вдоль $z$.
# Электрон стартует из состояния покоя. По задаче 2.26 методички траектория - обыкновенная
# циклоида, а центр дрейфует вдоль $x$ со скоростью
# 
# $$v_{др} = \frac{E}{B},$$
# 
# которая не зависит от начальной скорости. Точное решение для электрона, стартующего из покоя:
# 
# $$v_x = \frac{E}{B}(1 - \cos\omega t), \quad v_y = -\frac{E}{B}\sin\omega t,$$
# 
# $$x = \frac{E}{B}\left(t - \frac{\sin\omega t}{\omega}\right), \quad
# y = -\frac{E}{B\omega}(1 - \cos\omega t), \qquad \omega = \frac{|q|B}{m}.$$

E0, B0 = 1000.0, 1e-3                          # В/м и Тл

def E3(r):
    return np.array([0.0, E0, 0.0])

def B3(r):
    return np.array([0.0, 0.0, B0])

w = abs(q)*B0/m
T = 2*np.pi/w
v_dr = E0/B0                                   # дрейфовая скорость из теории
print('Теория: v_др = E/B = %.3f * 10^6 м/с, период T = %.2f нс' % (v_dr/1e6, T*1e9))

# электрон стартует из покоя, считаем 2,5 оборота
dt = T/2000
r, v = simulate_trajectory(E3, B3, np.zeros(3), np.zeros(3), dt, 5000)
t = np.arange(len(r)) * dt

a   = get_acceleration(E3, B3, r, v)
E_p = field_along(E3, r)
B_p = field_along(B3, r)

# формула циклоиды
x_th = v_dr*(t - np.sin(w*t)/w)
y_th = -v_dr*(1 - np.cos(w*t))/w

fig, ax = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)

ax[0, 0].plot(x_th*1e3, y_th*1e3, 'k--', label='формула')
ax[0, 0].plot(r[:, 0]*1e3, r[:, 1]*1e3, 'tab:blue', label='расчёт')
ax[0, 0].set_xlabel('x, мм'); ax[0, 0].set_ylabel('y, мм')
ax[0, 0].set_title('Траектория (циклоида)')
ax[0, 0].grid(alpha=0.3); ax[0, 0].legend(loc='lower right')
draw_fields(ax[0, 0], [(E3, 'tab:red', 'E'), (B3, 'tab:blue', 'B')])

ax[0, 1].plot(t*1e9, v[:, 0]/1e6, 'tab:green', label='$v_x$')
ax[0, 1].plot(t*1e9, v[:, 1]/1e6, 'tab:red', label='$v_y$')
ax[0, 1].axhline(v_dr/1e6, color='k', ls='--', label='E/B')
ax[0, 1].set_xlabel('t, нс'); ax[0, 1].set_ylabel('v, $10^6$ м/с')
ax[0, 1].set_title('Скорость'); ax[0, 1].grid(alpha=0.3); ax[0, 1].legend()

# два поля с разными единицами - рисуем на двух осях
ax[1, 0].plot(t*1e9, E_p[:, 1], 'tab:purple', label='$E_y$, В/м')
ax[1, 0].set_ylim(0, 1.5*E0)
ax[1, 0].set_xlabel('t, нс'); ax[1, 0].set_ylabel('$E_y$, В/м', color='tab:purple')
ax2 = ax[1, 0].twinx()
ax2.plot(t*1e9, B_p[:, 2]*1e3, 'tab:orange', ls='--', label='$B_z$, мТл')
ax2.set_ylim(0, 3*B0*1e3); ax2.set_ylabel('$B_z$, мТл', color='tab:orange')
ax[1, 0].set_title('Поля вдоль траектории (оба однородные)'); ax[1, 0].grid(alpha=0.3)

ax[1, 1].plot(t*1e9, a[:, 0]/1e14, 'tab:green', label='$a_x$')
ax[1, 1].plot(t*1e9, a[:, 1]/1e14, 'tab:red', label='$a_y$')
ax[1, 1].plot(t*1e9, np.linalg.norm(a, axis=1)/1e14, 'k--', label='|a|')
ax[1, 1].set_xlabel('t, нс'); ax[1, 1].set_ylabel('a, $10^{14}$ м/с$^2$')
ax[1, 1].set_title('Ускорение'); ax[1, 1].grid(alpha=0.3); ax[1, 1].legend()
plt.savefig('case3_crossed_EB.png', dpi=130)
plt.close()

last = t > t[-1] - T                           # последний полный период
print('Расчёт: средняя v_x за период = %.4f * 10^6 м/с' % (np.mean(v[last, 0])/1e6))
print('Глубина циклоиды по y: %.2f мм (теория 2E/(B*w) = %.2f мм)' % (-r[:, 1].min()*1e3, 2*v_dr/w*1e3))
print('Ускорение в начале: %.3f * 10^14 м/с^2 (теория eE/m = %.3f)' % (np.linalg.norm(a[0])/1e14, e*E0/m/1e14))
print('Максимальное расхождение с формулой: %.1e мм' % (np.max(np.abs(r[:, 1] - y_th))*1e3))


# ## 4. Неоднородное электрическое поле: цилиндрический конденсатор
# 
# Берём электроды магнетрона из задачи 2.27 методички (без магнитного поля):
# катод радиусом $a = 0{,}5$ мм и анод радиусом $b = 5$ мм, напряжение $U = 100$ В.
# Потенциал и напряжённость зависят от радиуса:
# 
# $$\varphi(r) = U\,\frac{\ln(r/a)}{\ln(b/a)}, \qquad
# \vec E(r) = -\frac{U}{r\ln(b/a)}\,\vec e_r.$$
# 
# Поле задано функцией координат: у катода оно в 10 раз сильнее, чем у анода.
# Электрон вылетает с поверхности катода с чисто тангенциальной скоростью;
# сила $q\vec E$ тянет его к аноду. Запустим два случая: медленный
# ($1{,}5\cdot10^6$ м/с) и быстрый ($6\cdot10^6$ м/с) - у быстрого больше момент
# импульса, поэтому он сильнее обходит катод перед тем, как уйти к аноду.
# Поле - центральное, поэтому должна сохраняться энергия $\frac{mv^2}{2} - e\varphi(r)$.

a_cat, b_an, U = 0.5e-3, 5e-3, 100.0           # радиус катода, радиус анода, напряжение
k = U/np.log(b_an/a_cat)

def E4(r):
    """Поле цилиндрического конденсатора: E = -k/r, направлено вдоль радиуса. Зависит от координат."""
    rho2 = r[0]**2 + r[1]**2
    return -k/rho2*np.array([r[0], r[1], 0.0])

def phi(r):
    """Потенциал поля (нужен только для проверки энергии)."""
    return U*np.log(np.hypot(r[0], r[1])/a_cat)/np.log(b_an/a_cat)

B4 = no_field

fig, ax = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)

for v0, color in [(1.5e6, 'tab:blue'), (6e6, 'tab:red')]:
    dt = 2e-13
    r, v = simulate_trajectory(E4, B4, np.array([a_cat, 0, 0]), np.array([0, v0, 0]), dt, 25000)

    # обрезаем расчёт в момент, когда электрон долетел до анода
    dist = np.hypot(r[:, 0], r[:, 1])
    hit = np.where(dist >= b_an)[0]
    if len(hit) > 0:
        r = r[:hit[0] + 1]
        v = v[:hit[0] + 1]
    t = np.arange(len(r)) * dt

    a = get_acceleration(E4, B4, r, v)
    speed = np.linalg.norm(v, axis=1)
    W = 0.5*m*speed**2 - e*np.array([phi(p) for p in r])    # полная энергия (должна не меняться)
    angle = np.degrees(np.arctan2(r[-1, 1], r[-1, 0]))       # на какой угол успел повернуть
    v_th = np.sqrt(v0**2 + 2*e*U/m)                          # скорость у анода из закона сохранения энергии
    print('v0 = %.1f*10^6 м/с: время полёта %.2f нс, скорость у анода %.2f (теория %.2f) *10^6 м/с, '
          'угол поворота %.0f град'
          % (v0/1e6, t[-1]*1e9, speed[-1]/1e6, v_th/1e6, angle))
    print('    ускорение: у катода %.1f, у анода %.1f (10^15 м/с^2), энергия менялась на %.1e %%'
          % (np.linalg.norm(a[0])/1e15, np.linalg.norm(a[-1])/1e15, 100*(W.max() - W.min())/abs(W[0])))

    label = '$v_0$ = %.1f$\\cdot10^6$ м/с' % (v0/1e6)
    ax[0, 0].plot(r[:, 0]*1e3, r[:, 1]*1e3, color, label=label)
    ax[1, 0].plot(t*1e9, np.linalg.norm(a, axis=1)/1e15, color, label=label)
    ax[1, 1].plot(t*1e9, speed/1e6, color, label=label)

ax[0, 0].add_patch(plt.Circle((0, 0), a_cat*1e3, fill=False, color='k', lw=1.5))
ax[0, 0].add_patch(plt.Circle((0, 0), b_an*1e3, fill=False, color='k', lw=1.5, ls='--'))
ax[0, 0].set_xlabel('x, мм'); ax[0, 0].set_ylabel('y, мм')
ax[0, 0].set_title('Траектории (малая окружность - катод, пунктир - анод)')
ax[0, 0].set_aspect('equal'); ax[0, 0].grid(alpha=0.3); ax[0, 0].legend()
draw_fields(ax[0, 0], [(E4, 'tab:red', 'E')], where=lambda x, y: a_cat*1e3 < np.hypot(x, y) < b_an*1e3)

# поле как функция расстояния от оси
rs = np.linspace(a_cat, b_an, 300)
ax[0, 1].plot(rs*1e3, [np.linalg.norm(E4([x, 0, 0]))/1e3 for x in rs], 'tab:purple')
ax[0, 1].set_xlabel('r, мм'); ax[0, 1].set_ylabel('|E|, кВ/м')
ax[0, 1].set_title('Электрическое поле (зависит от r)'); ax[0, 1].grid(alpha=0.3)

ax[1, 0].set_xlabel('t, нс'); ax[1, 0].set_ylabel('|a|, $10^{15}$ м/с$^2$')
ax[1, 0].set_title('Ускорение'); ax[1, 0].grid(alpha=0.3); ax[1, 0].legend()

ax[1, 1].set_xlabel('t, нс'); ax[1, 1].set_ylabel('|v|, $10^6$ м/с')
ax[1, 1].set_title('Скорость'); ax[1, 1].grid(alpha=0.3); ax[1, 1].legend()
plt.savefig('case4_nonuniform_E.png', dpi=130)
plt.close()


# ## 5. Неоднородное магнитное поле: два проводника с током
# 
# Ситуация задачи 2.24 методички: два параллельных проводника радиусом $R = 0{,}5$ мм
# с противоположными токами $I = 10$ А, расстояние между осями $a = 10$ мм.
# Движение рассматриваем в плоскости, содержащей оба проводника; в этой плоскости
# поле перпендикулярно ей и складывается из полей двух проводников:
# 
# $$B(x) = \frac{\mu_0 I}{2\pi}\left(\frac{1}{x} + \frac{1}{a - x}\right).$$
# 
# Поле задано функцией: у поверхности оно $4{,}1$ мТл, на середине пути $0{,}42$ мТл.
# Электрон вылетает с поверхности первого проводника вдоль $x$.
# Граничную скорость найдём из того, что магнитное поле меняет направление импульса,
# но не модуль: электрон развернётся, когда поперечный прирост импульса
# $e\int B\,dx$ сравняется с $mv_0$. Отсюда
# 
# $$v_{min} = \frac{e\mu_0 I}{\pi m}\ln\frac{a-R}{R}.$$
# 
# Рассмотрим три скорости: меньше $v_{min}$, равная ей и больше.

I, R, a_w = 10.0, 0.5e-3, 10e-3                # ток, радиус провода, расстояние между осями

def B5(r):
    """Поле двух проводников в плоскости между ними (0 < x < a). Зависит от x."""
    x = r[0]
    return np.array([0.0, 0.0, mu0*I/(2*np.pi)*(1/x + 1/(a_w - x))])

E5 = no_field

v_min = e*mu0*I/(np.pi*m)*np.log((a_w - R)/R)  # граничная скорость из теории
print('B у поверхности провода: %.2f мТл, посередине: %.2f мТл' % (B5([R, 0, 0])[2]*1e3, B5([a_w/2, 0, 0])[2]*1e3))
print('Граничная скорость v_min = %.3f * 10^6 м/с\n' % (v_min/1e6))

fig, ax = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)

cases = [(1.4e6, 'tab:blue',  '1,4$\\cdot10^6$ м/с (меньше $v_{min}$)'),
         (v_min,  'tab:green', '$v_{min}$ = 2,07$\\cdot10^6$ м/с'),
         (3.5e6,  'tab:red',   '3,5$\\cdot10^6$ м/с (больше $v_{min}$)')]

for v0, color, label in cases:
    dt = 5e-13
    r, v = simulate_trajectory(E5, B5, np.array([R, 0, 0]), np.array([v0, 0, 0]), dt, 60000)

    # обрезаем расчёт, если электрон долетел до второго провода или вернулся к первому
    stop_idx = np.where((r[:, 0] >= a_w - R) | (r[:, 0] <= R - 1e-7))[0]
    if len(stop_idx) > 0:
        r = r[:stop_idx[0] + 1]
        v = v[:stop_idx[0] + 1]
    t = np.arange(len(r)) * dt

    a = get_acceleration(E5, B5, r, v)
    speed = np.linalg.norm(v, axis=1)

    ax[0, 0].plot(r[:, 0]*1e3, r[:, 1]*1e3, color, label=label)
    ax[1, 0].plot(t*1e9, np.linalg.norm(a, axis=1)/1e15, color, label=label)
    ax[1, 1].plot(t*1e9, speed/1e6, color, label=label)

    if r[:, 0].max() >= a_w - R - 1e-5:
        itog = 'дошёл до поверхности второго провода'
    else:
        itog = 'развернулся и вернулся к первому проводу'
    print('v0 = %.2f*10^6 м/с: макс. x = %.2f мм, время %.1f нс, макс. ускорение %.2f*10^15 м/с^2, |v| менялась на %.1e %% -> %s'
          % (v0/1e6, r[:, 0].max()*1e3, t[-1]*1e9, np.linalg.norm(a, axis=1).max()/1e15,
             100*(speed.max() - speed.min())/speed[0], itog))

ax[0, 0].axvspan(-R*1e3, R*1e3, color='0.8'); ax[0, 0].axvspan((a_w - R)*1e3, (a_w + R)*1e3, color='0.8')
ax[0, 0].set_xlim(-1, 11); ax[0, 0].set_xlabel('x, мм'); ax[0, 0].set_ylabel('y, мм')
ax[0, 0].set_title('Траектории (серое - провода)')
ax[0, 0].grid(alpha=0.3); ax[0, 0].legend(fontsize=8)
draw_fields(ax[0, 0], [(B5, 'tab:blue', 'B')], where=lambda x, y: R*1e3 < x < (a_w - R)*1e3)

# поле как функция x
xs = np.linspace(R, a_w - R, 300)
ax[0, 1].plot(xs*1e3, [B5([x, 0, 0])[2]*1e3 for x in xs], 'tab:purple')
ax[0, 1].set_xlabel('x, мм'); ax[0, 1].set_ylabel('B, мТл')
ax[0, 1].set_title('Магнитное поле (зависит от x)'); ax[0, 1].grid(alpha=0.3)

ax[1, 0].set_xlabel('t, нс'); ax[1, 0].set_ylabel('|a|, $10^{15}$ м/с$^2$')
ax[1, 0].set_title('Ускорение'); ax[1, 0].grid(alpha=0.3); ax[1, 0].legend(fontsize=8)

ax[1, 1].set_xlabel('t, нс'); ax[1, 1].set_ylabel('|v|, $10^6$ м/с')
ax[1, 1].set_title('Скорость (магнитное поле её не меняет)'); ax[1, 1].grid(alpha=0.3); ax[1, 1].legend(fontsize=8)
plt.savefig('case5_nonuniform_B.png', dpi=130)
plt.close()
