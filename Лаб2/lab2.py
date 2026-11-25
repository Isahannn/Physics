"""Лабораторная работа 2. Изучение броуновского движения.

Проверка формулы Эйнштейна <ΔS²> = 4·D·t по координатам одной частицы,
снятым через равные промежутки времени τ.
"""
import os
import re
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import xlrd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference, ScatterChart, Series
from openpyxl.chart.data_source import NumDataSource, NumRef
from openpyxl.chart.error_bar import ErrorBars
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "ЛР 2", "tablitsa_pyltsa.xls")
OUT = os.path.join(HERE, "plots")
XLSX = os.path.join(HERE, "Результаты_ЛР2.xlsx")
os.makedirs(OUT, exist_ok=True)

TAU = 4.0          # шаг по времени между кадрами, с (из шапки таблицы: dt = 4 s)
K_MAX = 9          # t = τ, 2τ, …, 9τ (столбцы таблицы)
# Масштаб изображения, мкм на пиксель. Если преподаватель даст значение,
# впишите его сюда — программа пересчитает D в мкм²/с и м²/с и найдёт размер частицы.
SCALE_UM_PER_PX = None
# Пока точного масштаба нет, размер считается для типичных масштабов объектива 40х с камерой
SCALES_UM_PER_PX = (0.100, 0.125, 0.150, 0.175, 0.200)

K_B = 1.380649e-23   # постоянная Больцмана, Дж/К
T_K = 293.0          # температура в комнате, К (20 °C)
ETA = 1.0e-3         # вязкость эмульсии, Па·с (берём как у воды при 20 °C)

# Цвета: синий — эксперимент, оранжевый — аппроксимация, бирюзовый — отметки начала,
# серый — вспомогательные линии и подписи. Палитра проверена на различимость для дальтоников.
BLUE, ORANGE, AQUA, GRAY, GRID = "#2a78d6", "#eb6834", "#1baf7a", "#52514e", "#dcdbd7"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlepad": 12,
    "axes.labelsize": 11, "axes.labelcolor": GRAY, "axes.edgecolor": "#8a8984",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.prop_cycle": matplotlib.cycler(color=[BLUE, ORANGE, AQUA]),
    "xtick.color": GRAY, "ytick.color": GRAY,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.7,
    "legend.frameon": False, "legend.fontsize": 9.5,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


def load_coords(path):
    """Читает координаты x, y (пиксели) с первого листа, пока они заполнены."""
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    pts = []
    for r in range(2, sh.nrows):
        x, y = sh.cell_value(r, 1), sh.cell_value(r, 2)
        if x == "" or y == "":
            break
        pts.append((float(x), float(y)))
    return np.array(pts)


def msd(xy, k_max):
    """Для каждого k: все квадраты смещений (ΔS)² между точками i и i+k (как в Таблице 1)."""
    sq = []
    for k in range(1, k_max + 1):
        d = xy[k:] - xy[:-k]
        sq.append((d**2).sum(axis=1))
    return sq


def fit_through_zero(t, s2):
    """МНК для прямой <ΔS²> = a·t (через начало координат, как в формуле Эйнштейна)."""
    a = (t * s2).sum() / (t * t).sum()
    resid = s2 - a * t
    da = np.sqrt((resid**2).sum() / (len(t) - 1) / (t * t).sum())
    return a, da


def plot_trajectory(xy):
    fig, ax = plt.subplots(figsize=(6.5, 6))
    ax.plot(xy[:, 0], xy[:, 1], "-o", ms=3.5, lw=0.9, color=BLUE, alpha=0.75, label="путь частицы")
    ax.plot(*xy[0], "o", ms=10, color=AQUA, mec="white", mew=1.2, label="начало (точка 1)")
    ax.plot(*xy[-1], "s", ms=10, color=ORANGE, mec="white", mew=1.2, label=f"конец (точка {len(xy)})")
    ax.set(title="Траектория броуновской частицы", xlabel="x, пиксели", ylabel="y, пиксели", aspect="equal")
    ax.invert_yaxis()  # у изображения ось y направлена вниз
    ax.legend()
    save(fig, "trajectory.png")


def plot_msd(t, s2, err, a, da, a2, b2):
    tt = np.linspace(0, t.max() * 1.05, 100)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.errorbar(t, s2, yerr=err, fmt="o", ms=7, capsize=4, lw=1.2, color=BLUE, mec="white", mew=0.8,
                label="эксперимент ⟨ΔS²⟩")
    ax.plot(tt, a * tt, color=ORANGE, lw=2.2, label=f"⟨ΔS²⟩ = a·t,  a = {a:.0f} ± {da:.0f} пикс²/с")
    ax.plot(tt, a2 * tt + b2, "--", color=GRAY, lw=1.4, label=f"⟨ΔS²⟩ = a·t + b,  a = {a2:.0f}, b = {b2:.0f}")
    ax.set(title="Зависимость среднего квадрата смещения от времени",
           xlabel="t, с", ylabel="⟨ΔS²⟩, пикс²", xlim=(0, None), ylim=(0, None))
    ax.legend()
    save(fig, "msd.png")


def plot_steps(xy):
    d = np.diff(xy, axis=0)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for i, name in enumerate(("Δx", "Δy")):
        v = d[:, i]
        sig = v.std(ddof=1)
        ax[i].hist(v, bins=12, density=True, color=BLUE, alpha=0.8, edgecolor="white", linewidth=1.0,
                   label="эксперимент")
        g = np.linspace(v.min() - 10, v.max() + 10, 200)
        ax[i].plot(g, np.exp(-(g - v.mean())**2 / (2 * sig**2)) / (sig * np.sqrt(2 * np.pi)),
                   color=ORANGE, lw=2.2, label=f"Гаусс, σ = {sig:.1f}")
        ax[i].set(title=f"Распределение смещений {name} за τ = {TAU:.0f} с", xlabel=f"{name}, пиксели")
        ax[i].legend()
    save(fig, "steps_hist.png")


# Оформление таблицы (те же цвета, что на графиках)
HEAD, SUB, TINT, LINE = "184F95", "CDE2FB", "FBE3D8", "DCDBD7"
BOX = Border(left=Side(style="thin", color=LINE), right=Side(style="thin", color=LINE),
             top=Side(style="thin", color=LINE), bottom=Side(style="thin", color=LINE))


def _hex(color):
    return color.lstrip("#").upper()


def _fill(color):
    return PatternFill("solid", fgColor=color)


def _prepare_axes(ch, xtitle, ytitle):
    ch.x_axis.title, ch.y_axis.title = xtitle, ytitle
    ch.x_axis.delete = ch.y_axis.delete = False   # иначе новые версии Excel прячут оси
    ch.legend.position = "b"


def _line_style(series, color, width=28575, dash=None, marker="none", size=7):
    series.graphicalProperties = GraphicalProperties()
    series.graphicalProperties.line.solidFill = _hex(color)
    series.graphicalProperties.line.width = width
    if dash:
        series.graphicalProperties.line.dashStyle = dash
    series.marker.symbol = marker
    if marker != "none":
        series.marker.size = size
        series.marker.graphicalProperties = GraphicalProperties(solidFill=_hex(color))
        series.marker.graphicalProperties.line.solidFill = "FFFFFF"
    series.smooth = False


def _hist_chart(wg, top, title, xtitle, anchor):
    """Столбики — эксперимент, оранжевая кривая — Гаусс; данные лежат на листе «Графики»."""
    bar = BarChart()
    bar.type, bar.gapWidth, bar.title = "col", 8, title
    bar.add_data(Reference(wg, min_col=2, min_row=top, max_row=top + 12), titles_from_data=True)
    bar.set_categories(Reference(wg, min_col=1, min_row=top + 1, max_row=top + 12))
    bar.series[0].graphicalProperties = GraphicalProperties(solidFill=_hex(BLUE))
    bar.series[0].graphicalProperties.line.solidFill = "FFFFFF"
    line = LineChart()
    line.add_data(Reference(wg, min_col=3, min_row=top, max_row=top + 12), titles_from_data=True)
    _line_style(line.series[0], ORANGE)
    line.series[0].smooth = True
    bar += line
    _prepare_axes(bar, xtitle, "плотность вероятности")
    bar.height, bar.width = 9.5, 17
    wg.add_chart(bar, anchor)


def write_xlsx(xy, sq, t, s2, err, a, da, D, a2, b2):
    """Заполненная таблица в виде Таблицы 1 из методички, лист с итогами и лист с графиками."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Частица 1"
    bold = Font(bold=True)
    white = Font(bold=True, color="FFFFFF")
    c = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws["A1"], ws["B1"], ws["D1"] = "№", "Координаты частицы", f"(ΔS)², пикс²   (τ = {TAU:.0f} с)"
    ws.merge_cells("B1:C1")
    ws.merge_cells(start_row=1, start_column=4, end_row=1, end_column=3 + K_MAX)
    ws["B2"], ws["C2"] = "x, пикс", "y, пикс"
    for k in range(1, K_MAX + 1):
        ws.cell(2, 3 + k, f"пара i–(i+{k})\nt = {k}τ = {k * TAU:.0f} с")
    n = len(xy)
    first, last = 3, 2 + n
    for i in range(n):
        r = first + i
        ws.cell(r, 1, i + 1)
        ws.cell(r, 2, xy[i, 0])
        ws.cell(r, 3, xy[i, 1])
        for k in range(1, K_MAX + 1):
            if i + k < n:
                # формула, чтобы в Excel было видно, как считается каждое число
                ws.cell(r, 3 + k, f"=(B{r + k}-B{r})^2+(C{r + k}-C{r})^2")
    r = last + 2
    labels = ("Σ(ΔS)²", "число пар n−k", "⟨ΔS²⟩ = Σ/(n−k)", "t, с")
    for j, lab in enumerate(labels):
        ws.cell(r + j, 1, lab)
        ws.merge_cells(start_row=r + j, start_column=1, end_row=r + j, end_column=3)
    for k in range(1, K_MAX + 1):
        col = get_column_letter(3 + k)
        ws.cell(r, 3 + k, f"=SUM({col}{first}:{col}{last - k})")
        ws.cell(r + 1, 3 + k, n - k)
        ws.cell(r + 2, 3 + k, f"={col}{r}/{col}{r + 1}")
        ws.cell(r + 3, 3 + k, k * TAU)
    last_col = 3 + K_MAX
    # шапка: тёмно-синяя строка и светло-синяя подшапка
    for row, fill, font in ((1, _fill(HEAD), white), (2, _fill(SUB), bold)):
        for col in range(1, last_col + 1):
            cell = ws.cell(row, col)
            cell.fill, cell.font, cell.alignment, cell.border = fill, font, c, BOX
    # данные: рамки, целые числа, теплее цвет у больших смещений
    for row in range(first, last + 1):
        for col in range(1, last_col + 1):
            cell = ws.cell(row, col)
            cell.border = BOX
            cell.number_format = "0"
            if col <= 3:
                cell.alignment = Alignment(horizontal="center")
    ws.conditional_formatting.add(
        f"D{first}:{get_column_letter(last_col)}{last}",
        ColorScaleRule(start_type="min", start_color="F4F8FD", end_type="max", end_color="86B6EF"))
    # итоговые строки: оранжевая заливка
    for j in range(4):
        for col in range(1, last_col + 1):
            cell = ws.cell(r + j, col)
            cell.fill, cell.border, cell.font = _fill(TINT), BOX, bold
            cell.number_format = "0.0" if j == 2 else "0"
            if col > 3:
                cell.alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 32
    ws.column_dimensions["A"].width = 8
    for k in range(2, 4 + K_MAX):
        ws.column_dimensions[get_column_letter(k)].width = 13
    ws.freeze_panes = "D3"

    ws2 = wb.create_sheet("Итог")
    ws2.append(["t, с", "⟨ΔS²⟩, пикс²", "число пар", "a·t (прямая), пикс²", "погрешность ⟨ΔS²⟩, пикс²"])
    for k in range(K_MAX):
        ws2.append([float(t[k]), round(float(s2[k]), 1), len(sq[k]), round(float(a * t[k]), 1),
                    round(float(err[k]), 1)])
    ws2.append([])
    ws2.append(["Наклон a, пикс²/с", round(a, 1), "±", round(da, 1)])
    ws2.append(["D = a/4, пикс²/с", round(D, 1), "±", round(da / 4, 1)])
    for col in range(1, 6):
        cell = ws2.cell(1, col)
        cell.fill, cell.font, cell.alignment, cell.border = _fill(HEAD), white, c, BOX
    for row in range(2, 2 + K_MAX):
        for col in range(1, 6):
            cell = ws2.cell(row, col)
            cell.border = BOX
            cell.alignment = Alignment(horizontal="center")
            cell.number_format = "0" if col in (1, 3) else "0.0"
    for row in (2 + K_MAX + 1, 2 + K_MAX + 2):
        for col in range(1, 5):
            cell = ws2.cell(row, col)
            cell.fill, cell.font, cell.border = _fill(TINT), bold, BOX
    ws2.row_dimensions[1].height = 32
    for col in "ABCDE":
        ws2.column_dimensions[col].width = 24

    # лист с данными для графиков и сами графики
    wg = wb.create_sheet("Графики")
    t_end = float(t.max()) * 1.05
    wg.append(["t, с", "a·t", "a·t + b"])
    wg.append([0.0, 0.0, round(float(b2), 1)])
    wg.append([round(t_end, 1), round(float(a * t_end), 1), round(float(a2 * t_end + b2), 1)])
    d = np.diff(xy, axis=0)
    tops = {}
    row0 = 6
    for i, name in enumerate(("Δx", "Δy")):
        v = d[:, i]
        sig = float(v.std(ddof=1))
        dens, edges = np.histogram(v, bins=12, density=True)
        mid = (edges[:-1] + edges[1:]) / 2
        gauss = np.exp(-(mid - v.mean())**2 / (2 * sig**2)) / (sig * np.sqrt(2 * np.pi))
        wg.cell(row0, 1, f"{name}, пикс (центр интервала)")
        wg.cell(row0, 2, "эксперимент")
        wg.cell(row0, 3, f"Гаусс, σ = {sig:.1f}")
        for j in range(12):
            wg.cell(row0 + 1 + j, 1, round(float(mid[j]), 1))
            wg.cell(row0 + 1 + j, 2, round(float(dens[j]), 5))
            wg.cell(row0 + 1 + j, 3, round(float(gauss[j]), 5))
        tops[name] = row0
        row0 += 16
    for row in wg.iter_rows(min_row=1, max_row=row0, max_col=3):
        for cell in row:
            if cell.value is not None:
                cell.border = BOX
    for top in (1, *tops.values()):
        for col in range(1, 4):
            cell = wg.cell(top, col)
            cell.fill, cell.font, cell.alignment = _fill(HEAD), white, c
    for col in "ABC":
        wg.column_dimensions[col].width = 20

    # график 1: ⟨ΔS²⟩ от t с погрешностями и двумя прямыми
    ch = ScatterChart()
    ch.title, ch.style, ch.scatterStyle = "Зависимость среднего квадрата смещения от времени", 2, "lineMarker"
    ch.height, ch.width = 10, 17
    xs = Reference(wg, min_col=1, min_row=2, max_row=3)
    l1 = Series(Reference(wg, min_col=2, min_row=2, max_row=3), xs,
                title=f"⟨ΔS²⟩ = a·t,  a = {a:.0f} ± {da:.0f} пикс²/с")
    _line_style(l1, ORANGE)
    l2 = Series(Reference(wg, min_col=3, min_row=2, max_row=3), xs,
                title=f"⟨ΔS²⟩ = a·t + b,  a = {a2:.0f}, b = {b2:.0f}")
    _line_style(l2, GRAY, width=19050, dash="dash")
    ex = Series(Reference(ws2, min_col=2, min_row=2, max_row=1 + K_MAX),
                Reference(ws2, min_col=1, min_row=2, max_row=1 + K_MAX), title="эксперимент ⟨ΔS²⟩")
    _line_style(ex, BLUE, marker="circle", size=8)
    ex.graphicalProperties.line.noFill = True
    errs = NumDataSource(numRef=NumRef(f=f"'Итог'!$E$2:$E${1 + K_MAX}"))
    ex.errBars = ErrorBars(errDir="y", errBarType="both", errValType="cust", plus=errs, minus=errs)
    ex.errBars.spPr = GraphicalProperties(ln=LineProperties(solidFill=_hex(BLUE), w=15875))
    for s in (l1, l2, ex):
        ch.series.append(s)
    _prepare_axes(ch, "t, с", "⟨ΔS²⟩, пикс²")
    ch.x_axis.scaling.min = ch.y_axis.scaling.min = 0
    wg.add_chart(ch, "E2")

    # график 2: траектория (ось y вниз, как на изображении)
    tr = ScatterChart()
    tr.title, tr.style, tr.scatterStyle = "Траектория броуновской частицы", 2, "lineMarker"
    tr.height, tr.width = 14, 14
    xr = Reference(ws, min_col=2, min_row=first, max_row=last)
    yr = Reference(ws, min_col=3, min_row=first, max_row=last)
    path = Series(yr, xr, title="путь частицы")
    _line_style(path, BLUE, width=12700, marker="circle", size=4)
    start = Series(Reference(ws, min_col=3, min_row=first), Reference(ws, min_col=2, min_row=first),
                   title="начало (точка 1)")
    _line_style(start, AQUA, marker="circle", size=11)
    start.graphicalProperties.line.noFill = True
    end = Series(Reference(ws, min_col=3, min_row=last), Reference(ws, min_col=2, min_row=last),
                 title=f"конец (точка {n})")
    _line_style(end, ORANGE, marker="square", size=11)
    end.graphicalProperties.line.noFill = True
    for s in (path, start, end):
        tr.series.append(s)
    _prepare_axes(tr, "x, пиксели", "y, пиксели")
    tr.x_axis.scaling.min = float(np.floor(xy[:, 0].min() / 50) * 50)
    tr.x_axis.scaling.max = float(np.ceil(xy[:, 0].max() / 50) * 50)
    tr.y_axis.scaling.min = float(np.floor(xy[:, 1].min() / 50) * 50)
    tr.y_axis.scaling.max = float(np.ceil(xy[:, 1].max() / 50) * 50)
    tr.y_axis.scaling.orientation = "maxMin"
    tr.x_axis.crosses = "max"   # подписи x остаются внизу при перевёрнутой оси y
    wg.add_chart(tr, "Q2")

    # графики 3 и 4: распределения шагов
    _hist_chart(wg, tops["Δx"], f"Распределение смещений Δx за τ = {TAU:.0f} с", "Δx, пиксели", "E30")
    _hist_chart(wg, tops["Δy"], f"Распределение смещений Δy за τ = {TAU:.0f} с", "Δy, пиксели", "Q30")
    wb.save(XLSX)
    _store_formula_results(xy)


def _store_formula_results(xy):
    """openpyxl не сохраняет результаты формул, и просмотрщики без пересчёта показывают пустые ячейки.
    Дописываем посчитанные значения в <v> каждой формулы листа «Частица 1»; сами формулы не меняются.
    Заодно ставим теги погрешностей графика 1 в порядке, который требует Excel."""
    n = len(xy)
    vals = {}
    for k in range(1, K_MAX + 1):
        col = get_column_letter(3 + k)
        pairs = ((xy[k:] - xy[:-k])**2).sum(axis=1)
        for i, v in enumerate(pairs):
            vals[f"{col}{3 + i}"] = float(v)
        vals[f"{col}{n + 4}"] = float(pairs.sum())
        vals[f"{col}{n + 6}"] = float(pairs.mean())

    def fill(m):
        v = vals.get(m.group(1))
        if v is None:
            return m.group(0)
        return f'<c r="{m.group(1)}"{m.group(2)}><f>{m.group(3)}</f><v>{v!r}</v></c>'

    tmp = XLSX + ".tmp"
    with zipfile.ZipFile(XLSX) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                text = re.sub(r'<c r="([A-Z]+\d+)"([^>]*)><f>([^<]*)</f><v\s*/?>(?:</v>)?</c>', fill,
                              data.decode("utf-8"))
                data = text.encode("utf-8")
            elif item.filename == "xl/charts/chart1.xml":
                # по схеме OOXML в errBars сначала <plus>, потом <minus>; openpyxl пишет наоборот
                text = re.sub(r"<minus>(.*?)</minus><plus>(.*?)</plus>", r"<plus>\2</plus><minus>\1</minus>",
                              data.decode("utf-8"))
                data = text.encode("utf-8")
            zout.writestr(item, data)
    os.replace(tmp, XLSX)


def main():
    xy = load_coords(SRC)
    n = len(xy)
    sq = msd(xy, K_MAX)
    k = np.arange(1, K_MAX + 1)
    t = k * TAU
    s2 = np.array([v.mean() for v in sq])
    err = np.array([v.std(ddof=1) / np.sqrt(len(v)) for v in sq])

    a, da = fit_through_zero(t, s2)
    a2, b2 = np.polyfit(t, s2, 1)
    r = np.corrcoef(t, s2)[0, 1]
    D, dD = a / 4, da / 4

    plot_trajectory(xy)
    plot_msd(t, s2, err, a, da, a2, b2)
    plot_steps(xy)
    write_xlsx(xy, sq, t, s2, err, a, da, D, a2, b2)

    print(f"Точек: n = {n}, τ = {TAU} с, полное время наблюдения {(n - 1) * TAU:.0f} с")
    print(" k   t,с  пар   <ΔS²>,пикс²   ±σ")
    for i in range(K_MAX):
        print(f"{k[i]:2d}  {t[i]:4.0f}  {len(sq[i]):3d}  {s2[i]:10.1f}  {err[i]:7.1f}")
    print(f"Прямая через 0:  a = {a:.1f} ± {da:.1f} пикс²/с  ->  D = a/4 = {D:.1f} ± {dD:.1f} пикс²/с")
    print(f"Прямая a·t+b:    a = {a2:.1f} пикс²/с, b = {b2:.0f} пикс²  ->  D = {a2 / 4:.1f} пикс²/с")
    print(f"Коэффициент корреляции r = {r:.4f}")
    d1 = np.diff(xy, axis=0)
    print(f"<Δx²>(τ) = {(d1[:, 0]**2).mean():.0f}, <Δy²>(τ) = {(d1[:, 1]**2).mean():.0f} пикс²")
    print(f"Средний шаг: <Δx> = {d1[:, 0].mean():.2f}, <Δy> = {d1[:, 1].mean():.2f} пикс")
    print(f"\nРазмер частицы a = kT/(6πηD), T = {T_K:.0f} К, η = {ETA:.1e} Па·с")
    print(" мкм/пикс   D, мкм²/с     D, м²/с      радиус a, мкм     диаметр, мкм")
    for s in ((SCALE_UM_PER_PX,) if SCALE_UM_PER_PX else SCALES_UM_PER_PX):
        a_um, da_um, D_um = particle_radius(D, dD, s)
        print(f"  {s:.3f}    {D_um:8.3f}    {D_um * 1e-12:.2e}    {a_um:.3f} ± {da_um:.3f}    {2 * a_um:.2f}")


def particle_radius(D_px, dD_px, scale_um):
    """Радиус частицы по формуле Стокса–Эйнштейна D = kT/(6πηa).
    D_px в пикс²/с, scale_um в мкм/пикс. Возвращает радиус и его погрешность в мкм и D в мкм²/с.
    Погрешность только от D: a ∝ 1/D, поэтому относительные ошибки равны."""
    D_um = D_px * scale_um**2
    a = K_B * T_K / (6 * np.pi * ETA * D_um * 1e-12)
    return a * 1e6, a * 1e6 * dD_px / D_px, D_um


if __name__ == "__main__":
    main()
