from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import font_manager


PROJECT = Path(__file__).resolve().parent
FONT = font_manager.findfont("DejaVu Sans")
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

BLUE = "#123B5D"
ACCENT = "#0072B2"
LIGHT_BLUE = "#EAF2F8"
TEXT = "#17212B"
MUTED = "#5B6870"


def page(size=(8.27, 11.69), dark=False):
    fig = plt.figure(figsize=size, facecolor=BLUE if dark else "white")
    return fig


def title(fig, text, subtitle=None, page_number=None, dark=False):
    color = "white" if dark else BLUE
    sub_color = "#D9E7F2" if dark else MUTED
    fig.text(0.06, 0.94, text, fontsize=22, fontweight="bold", color=color, va="top")
    if subtitle:
        fig.text(0.06, 0.895, subtitle, fontsize=10.5, color=sub_color, va="top")
    if page_number is not None:
        fig.text(0.94, 0.025, str(page_number), fontsize=8, color=sub_color, ha="right")
    if not dark:
        fig.add_artist(plt.Line2D([0.06, 0.94], [0.965, 0.965], color="#D8E0E6", lw=0.8))


def text(fig, value, x, y, size=11, color=TEXT, weight="normal", ha="left", va="top"):
    fig.text(x, y, value, fontsize=size, color=color, fontweight=weight, ha=ha, va=va)


def image(fig, name, rect):
    ax = fig.add_axes(rect)
    ax.imshow(plt.imread(PROJECT / name))
    ax.axis("off")
    return ax


def table(fig, rows, rect, fontsize=8.5):
    ax = fig.add_axes(rect)
    ax.axis("off")
    t = ax.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(fontsize)
    t.scale(1, 1.55)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor("#C9D3DB")
        cell.set_linewidth(0.5)
        cell.PAD = 0.4
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        elif r % 2 == 0:
            cell.set_facecolor(LIGHT_BLUE)
    return ax


def report_pdf():
    out = PROJECT / "ОТЧЁТ.pdf"
    with PdfPages(out) as pdf:
        # 1
        fig = page()
        text(fig, "Итоговый проект", 0.5, 0.84, 13, MUTED, ha="center")
        text(fig, "Анализ доли отказов по", 0.5, 0.76, 22, BLUE, "bold", ha="center")
        text(fig, "ипотечным заявкам в зависимости от суммы кредита", 0.5, 0.70, 18, BLUE, "bold", ha="center")
        text(fig, "Хан Кирилл | Пан Олег | Песковатсков Александер | Группа Т.МО31", 0.5, 0.61, 11, MUTED, ha="center")
        text(fig, "Главный результат", 0.08, 0.48, 14, ACCENT, "bold")
        text(fig, "Доля отказов: 17,22% до 300 000 USD и 7,57% от 1 000 000 USD.\nМинимум наблюдается в диапазоне 750 000-999 999 USD: 6,26%.", 0.08, 0.43, 12, BLUE, "bold")
        text(fig, "Цель работы", 0.08, 0.30, 13, ACCENT, "bold")
        text(fig, "Проверить, различается ли доля отказов между заявками с разными суммами кредита.\nАнализ носит описательный характер и не доказывает причинность.", 0.08, 0.255, 11, TEXT)
        text(fig, "Данные: 6 830 опубликованных записей HMDA за 2023 год по округу Колумбия, США.", 0.08, 0.12, 10.5, MUTED)
        pdf.savefig(fig)
        plt.close(fig)

        # 2
        fig = page(); title(fig, "1. Данные и метод", "Единица наблюдения - опубликованная запись об ипотечной заявке", 2)
        text(fig, "В основной расчёт входят строки с кодами решения 1, 2 и 3 и известной суммой кредита.", 0.08, 0.84, 11, TEXT)
        text(fig, "Основной показатель", 0.08, 0.75, 14, ACCENT, "bold")
        text(fig, "Доля отказов = число строк с action_taken = 3 /\nчисло строк с кодами 1, 2 и 3 x 100%.", 0.08, 0.70, 13, BLUE, "bold")
        text(fig, "Группы суммы заданы заранее: до 300 000; 300 000-499 999; 500 000-749 999;\n750 000-999 999; от 1 000 000 USD.", 0.08, 0.61, 11, TEXT)
        text(fig, "Поля", 0.08, 0.55, 14, ACCENT, "bold")
        table(fig, [
            ["Поле", "Смысл", "Единица"],
            ["loan_amount", "Сумма кредита", "USD"],
            ["action_taken", "Решение по заявке", "код 1, 2 или 3"],
            ["income", "Годовой доход", "тысячи USD"],
            ["lei", "Организация", "идентификатор"],
        ], [0.08, 0.27, 0.84, 0.22], 8.5)
        text(fig, "Коды решения: 1 - выдано, 2 - одобрено без получения кредита, 3 - отказ.", 0.08, 0.17, 10.5, MUTED)
        pdf.savefig(fig); plt.close(fig)

        # 3
        fig = page(); title(fig, "2. Исследовательский анализ данных", "Качество данных и распределение решений", 3)
        text(fig, "Сумма кредита заполнена во всех 6 830 строках. Доход неизвестен в 342 строках,\nпоэтому его используют только в отдельной проверке чувствительности.", 0.08, 0.85, 10.5, TEXT)
        table(fig, [
            ["Показатель", "Значение"],
            ["Всего записей", "6 830"], ["Выдано", "5 956"], ["Одобрено без получения", "183"],
            ["Отказано", "691"], ["Средняя сумма кредита", "670 199 USD"],
            ["Медиана суммы кредита", "505 000 USD"], ["Пропуски loan_amount", "0"], ["Пропуски income", "342"],
        ], [0.08, 0.56, 0.88, 0.25], 8.2)
        image(fig, "decisions_distribution.png", [0.08, 0.08, 0.84, 0.30])
        text(fig, "Общая доля отказов: 691 / 6 830 = 10,12%.", 0.08, 0.045, 10, MUTED)
        pdf.savefig(fig); plt.close(fig)

        # 4
        fig = page(); title(fig, "3. Основное сравнение", "Доля отказов выше для небольших кредитов", 4)
        image(fig, "denial_rate.png", [0.06, 0.53, 0.88, 0.30])
        text(fig, "В диапазоне до 300 000 USD доля отказов равна 17,22%.\nВ группе от 1 000 000 USD показатель равен 7,57%.", 0.08, 0.46, 10.5, TEXT)
        table(fig, [
            ["Диапазон", "Записей", "Отказов", "Доля"],
            ["До 300 000", "1 487", "256", "17,22%"],
            ["300 000-499 999", "1 836", "170", "9,26%"],
            ["500 000-749 999", "1 751", "143", "8,17%"],
            ["750 000-999 999", "831", "52", "6,26%"],
            ["От 1 000 000", "925", "70", "7,57%"],
        ], [0.08, 0.21, 0.84, 0.22], 8.1)
        pdf.savefig(fig); plt.close(fig)

        # 5
        fig = page(); title(fig, "4. Диагностика и чувствительность", "Размеры групп и проверка пропусков дохода", 5)
        text(fig, "Самая маленькая группа содержит 831 запись, самая большая - 1 836 записей.", 0.08, 0.85, 10.5, TEXT)
        image(fig, "group_sizes.png", [0.07, 0.52, 0.86, 0.29])
        image(fig, "sensitivity.png", [0.17, 0.08, 0.66, 0.31])
        text(fig, "Все записи: 10,12%. Известный доход: 9,65%. Разница: 0,47 п.п.", 0.08, 0.045, 10, MUTED)
        pdf.savefig(fig); plt.close(fig)

        # 6
        fig = page(); title(fig, "5. Объяснение и ограничения", "Наблюдаемая связь не равна причинному эффекту", 6)
        text(fig, "Альтернативное объяснение", 0.08, 0.84, 14, ACCENT, "bold")
        text(fig, "В диапазонах могут различаться доход заявителя,\nорганизация, тип заявки и другие признаки.", 0.08, 0.78, 12, BLUE, "bold")
        text(fig, "Ограничения", 0.08, 0.62, 14, ACCENT, "bold")
        text(fig, "Один регион и один год. Одна строка - опубликованная запись,\nа не обязательно отдельный заёмщик. Пропуски дохода не влияют\nна основной показатель, но ограничивают дополнительный анализ.", 0.08, 0.56, 11, TEXT)
        text(fig, "Вывод", 0.08, 0.38, 14, ACCENT, "bold")
        text(fig, "В данных HMDA за 2023 год доля отказов различается по диапазонам суммы кредита.\nМаксимум - до 300 000 USD, минимум - 750 000-999 999 USD.", 0.08, 0.32, 12, BLUE, "bold")
        text(fig, "Следующий шаг: учесть доход, организацию и характеристики заявки\nи проверить результат на другом годе.", 0.08, 0.14, 11, MUTED)
        pdf.savefig(fig); plt.close(fig)


def presentation_pdf():
    out = PROJECT / "ПРЕЗЕНТАЦИЯ.pdf"
    with PdfPages(out) as pdf:
        # 1 cover
        fig = page((13.333, 7.5), dark=True)
        fig.add_artist(plt.Rectangle((0, 0), 0.018, 1, transform=fig.transFigure, color=ACCENT))
        text(fig, "ИТОГОВЫЙ ПРОЕКТ", 0.07, 0.86, 14, "#A9D7F2", "bold")
        text(fig, "Доля отказов по ипотечным заявкам", 0.07, 0.70, 29, "white", "bold")
        text(fig, "Как меняется показатель при разных суммах кредита", 0.07, 0.58, 18, "#D9E7F2")
        text(fig, "Хан Кирилл | Пан Олег | Песковатсков Александер | Группа Т.МО31", 0.07, 0.17, 11, "#D9E7F2")
        text(fig, "HMDA, округ Колумбия, 2023 | Python, Pandas, Matplotlib", 0.07, 0.12, 11, "#D9E7F2")
        pdf.savefig(fig); plt.close(fig)

        # 2
        fig = page((13.333, 7.5)); title(fig, "Вопрос и способ расчёта", "Сравниваем заявки в пяти фиксированных диапазонах суммы", 2)
        text(fig, "Вопрос", 0.08, 0.72, 17, ACCENT, "bold")
        text(fig, "Как изменяется доля отказов по ипотечным заявкам\nв зависимости от суммы кредита?", 0.08, 0.63, 23, BLUE, "bold")
        text(fig, "Доля отказов = код 3 /\nкоды 1, 2 и 3 x 100%.", 0.57, 0.70, 18, TEXT)
        text(fig, "Диапазоны:\nдо 300 тыс.; 300-499 тыс.;\n500-749 тыс.; 750-999 тыс.;\nот 1 млн USD.", 0.57, 0.53, 15, MUTED)
        pdf.savefig(fig); plt.close(fig)

        # 3
        fig = page((13.333, 7.5)); title(fig, "6 830 записей, 691 отказ", "Сумма кредита заполнена полностью; доход неизвестен в 342 строках", 3)
        image(fig, "decisions_distribution.png", [0.06, 0.18, 0.56, 0.55])
        text(fig, "6 830", 0.77, 0.62, 31, BLUE, "bold", ha="center")
        text(fig, "всего записей", 0.77, 0.55, 14, MUTED, ha="center")
        text(fig, "691", 0.77, 0.38, 31, "#C23B3B", "bold", ha="center")
        text(fig, "отказ", 0.77, 0.31, 14, MUTED, ha="center")
        pdf.savefig(fig); plt.close(fig)

        # 4
        fig = page((13.333, 7.5)); title(fig, "Доля отказов выше для небольших кредитов", "17,22% до 300 тыс. USD против 7,57% от 1 млн USD", 4)
        image(fig, "denial_rate.png", [0.06, 0.16, 0.88, 0.62])
        text(fig, "Минимум наблюдается в диапазоне 750-999 тыс. USD: 6,26%.", 0.5, 0.09, 14, BLUE, "bold", ha="center")
        pdf.savefig(fig); plt.close(fig)

        # 5
        fig = page((13.333, 7.5)); title(fig, "Размеры групп помогают читать доли", "В группах от 831 до 1 836 записей", 5)
        image(fig, "group_sizes.png", [0.04, 0.19, 0.45, 0.55])
        image(fig, "median_loan_amount.png", [0.51, 0.19, 0.45, 0.55])
        text(fig, "Слева - размеры диапазонов. Справа - медианная сумма кредита по исходу заявки.", 0.5, 0.09, 14, MUTED, ha="center")
        pdf.savefig(fig); plt.close(fig)

        # 6
        fig = page((13.333, 7.5)); title(fig, "Пропуски дохода слегка меняют общий показатель", "Разница между полным набором и известным доходом: 0,47 п.п.", 6)
        image(fig, "sensitivity.png", [0.07, 0.18, 0.58, 0.56])
        text(fig, "10,12%", 0.80, 0.61, 26, BLUE, "bold", ha="center")
        text(fig, "все записи", 0.80, 0.54, 14, MUTED, ha="center")
        text(fig, "9,65%", 0.80, 0.38, 26, "#B56E00", "bold", ha="center")
        text(fig, "известный доход", 0.80, 0.31, 14, MUTED, ha="center")
        pdf.savefig(fig); plt.close(fig)

        # 7
        fig = page((13.333, 7.5)); title(fig, "Разница между группами не доказывает причинность", "Сумма кредита может отражать другие характеристики заявки", 7)
        text(fig, "Альтернативное объяснение", 0.08, 0.70, 17, ACCENT, "bold")
        text(fig, "Доход, организация\nи тип заявки могут\nразличаться между\nдиапазонами.", 0.08, 0.60, 16, BLUE, "bold")
        text(fig, "Ограничения", 0.58, 0.70, 17, ACCENT, "bold")
        text(fig, "Один регион, один год,\nопубликованные записи.\nРезультат описывает\nсвязь в этом срезе.", 0.60, 0.60, 16, TEXT)
        pdf.savefig(fig); plt.close(fig)

        # 8 close
        fig = page((13.333, 7.5), dark=True)
        fig.add_artist(plt.Rectangle((0, 0), 0.018, 1, transform=fig.transFigure, color=ACCENT))
        text(fig, "Итог", 0.07, 0.84, 25, "white", "bold")
        text(fig, "В этом срезе доля отказов различается\nпо диапазонам суммы кредита.", 0.07, 0.66, 27, "white", "bold")
        text(fig, "Следующий шаг: учесть доход, организацию и характеристики заявки\nи проверить результат на другом временном срезе.", 0.07, 0.42, 17, "#D9E7F2")
        text(fig, "Спасибо", 0.07, 0.12, 15, "#A9D7F2")
        pdf.savefig(fig); plt.close(fig)


if __name__ == "__main__":
    report_pdf()
    presentation_pdf()
    print("Созданы ОТЧЁТ.pdf и ПРЕЗЕНТАЦИЯ.pdf")
