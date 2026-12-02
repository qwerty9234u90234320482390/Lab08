"""Збирає report/report.pdf. Скріншоти report/pytest.png та report/mypy.png
(якщо існують) вставляються у розділ 3. Потрібен reportlab."""

from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)

HERE = Path(__file__).parent
FONTS = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Body", str(FONTS / "DejaVuSerif.ttf")))
pdfmetrics.registerFont(TTFont("Bold", str(FONTS / "DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Mono", str(FONTS / "DejaVuSansMono.ttf")))

body = ParagraphStyle("b", fontName="Body", fontSize=11, leading=16, alignment=TA_JUSTIFY, spaceAfter=6)
center = ParagraphStyle("c", parent=body, alignment=TA_CENTER, fontSize=13, leading=20)
h1 = ParagraphStyle("h", parent=body, fontName="Bold", fontSize=13, spaceBefore=10, spaceAfter=8)
item = ParagraphStyle("i", parent=body, leftIndent=18, bulletIndent=4)
code = ParagraphStyle("code", fontName="Mono", fontSize=8.5, leading=11, leftIndent=8)
cap = ParagraphStyle("cap", parent=body, alignment=TA_CENTER, fontSize=9.5)


def P(t: str) -> Paragraph:
    return Paragraph(t, body)


def L(t: str) -> Paragraph:
    return Paragraph(t, item, bulletText="•")


s: list = []
for t in [
    "МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ",
    "ЛЬВІВСЬКИЙ НАЦІОНАЛЬНИЙ УНІВЕРСИТЕТ<br/>ІМЕНІ ІВАНА ФРАНКА",
]:
    s += [Paragraph(f"<b>{t}</b>", center), Spacer(1, 10)]
s += [Spacer(1, 150), Paragraph("<b>ЗВІТ 8</b>", center), Spacer(1, 8)]
s += [
    Paragraph("з дисципліни “Функціональне програмування”", center),
    Paragraph("на тему «Алгебраїчні типи даних “по-Python’івськи”: Union, Literal, Protocol, match/case»", center),
    Spacer(1, 130),
]
for t in ["Виконав:", "Студент 2 курсу", "групи ФеП-23", "МАГОРА Максим", "", "Перевірив:", "СВАЛЕБА Сергій Андрійович"]:
    s.append(Paragraph(t, ParagraphStyle("r", parent=body, leftIndent=270, spaceAfter=2)))
s.append(PageBreak())

s += [
    L("Варіант: № 11"),
    L("Тема варіанта: Токени лексичного аналізатора"),
    L("ADT / вузли: NumberToken, NameToken, OperatorToken, EndToken"),
    L("Основне завдання: розбирати список токенів і класифікувати їх через match/case"),
    L("Додаткові вимоги: Literal[\"+\", \"-\", \"*\", \"/\"]; Protocol для токенів із позицією"),
    Paragraph("1. Мета роботи", h1),
    P("Освоєння алгебраїчних типів даних у Python: моделювання «суми варіантів» через незмінні "
      "dataclass-вузли та Union/TypeAlias, обмеження значень через Literal, структурні контракти через "
      "Protocol, структурний розбір даних за допомогою match/case, написання чистих функцій без "
      "мутації вхідних даних, а також перевірка коду за допомогою pytest та mypy --strict."),
    Paragraph("2. Опис реалізації та використані інструменти", h1),
    P("Проєкт розділено на модулі відповідно до рекомендованої структури здачі:"),
    L("<b>model.py</b> — ADT: <font name='Mono'>Token = NumberToken | NameToken | OperatorToken | EndToken</font>; "
      "усі вузли описано як <font name='Mono'>@dataclass(frozen=True)</font> із полем <font name='Mono'>pos</font>; "
      "<font name='Mono'>Op</font> і <font name='Mono'>TokenKind</font> — Literal; "
      "<font name='Mono'>HasPosition</font> — Protocol; <font name='Mono'>TokenTree</font> — рекурсивний псевдонім."),
    L("<b>evaluator.py</b> — чисті функції: tokenize (лексер), classify, classify_all, count_kinds, summarize, "
      "precedence, operators_in, check_syntax, last_position, flatten, depth."),
    L("<b>pretty.py</b> — текстове представлення: render, describe, render_stream, to_source."),
    L("<b>main.py</b> — демонстраційний запуск."),
    L("<b>tests/test_tokens.py</b> — pytest-тести; <b>mypy.ini</b>, <b>pyproject.toml</b> — налаштування."),
    Paragraph("Виконані вимоги варіанта № 11:", h1),
    L("<b>ADT:</b> чотири незмінні вузли та Union (TypeAlias) <font name='Mono'>Token</font>."),
    L("<b>Literal:</b> <font name='Mono'>Op = Literal[\"+\", \"-\", \"*\", \"/\"]</font> та "
      "<font name='Mono'>TokenKind</font>; функція parse_op перетворює символ на Literal через match."),
    L("<b>Protocol:</b> <font name='Mono'>HasPosition</font> (властивість pos, лише для читання); функція "
      "last_position приймає будь-які об’єкти з pos, зокрема й не токени (структурна типізація)."),
    L("<b>match/case:</b> classify, render, precedence, check_syntax, flatten, depth, tokenize "
      "(parse_op) — без ланцюгів isinstance та довгих if/elif."),
    L("<b>Вкладені структури:</b> рекурсивний <font name='Mono'>TokenTree</font> із функціями flatten і depth."),
    L("<b>Незмінність:</b> frozen-вузли, функції повертають нові значення (кортежі, словники)."),
    Paragraph("3. Результати тестування", h1),
    P("Написано 16 тестових функцій (21 перевірка з урахуванням параметризації). Вони покривають: "
      "класифікацію кожного варіанта токена; лексер (порожній рядок, пробіли, усі оператори, невідомий символ); "
      "підрахунок за видами та Summary; перевірку синтаксису (коректні та помилкові потоки, відсутній EndToken, "
      "порожній потік); Protocol HasPosition на токенах і сторонньому класі; вкладене дерево токенів; "
      "рендер і відновлення вихідного рядка; незмінність вузлів і відсутність мутації вхідних даних."),
    P("Запуск: <font name='Mono'>pytest -q</font>; перевірка типів: <font name='Mono'>mypy --strict .</font>"),
]
for fname, caption in [("pytest.png", "Рис. 1 — результат pytest -q"), ("mypy.png", "Рис. 2 — результат mypy --strict .")]:
    p = HERE / fname
    if p.exists():
        img = Image(str(p))
        scale = min(1.0, 15 * cm / img.drawWidth)
        img.drawWidth *= scale
        img.drawHeight *= scale
        s += [Spacer(1, 6), img, Paragraph(caption, cap)]

s += [
    Paragraph("Приклад роботи програми (python main.py):", h1),
    Preformatted(
        "Вхід: 'price * 3 + tax / 2'\n"
        "Токени: NAME(price) OP(*) NUM(3) OP(+) NAME(tax) OP(/) NUM(2) END\n"
        "  NAME(price)@0  -> name\n  OP(*)@6        -> operator\n  NUM(3)@8       -> number\n"
        "  OP(+)@10       -> operator\n  NAME(tax)@12   -> name\n  OP(/)@16       -> operator\n"
        "  NUM(2)@18      -> number\n  END@19         -> end\n"
        "Підсумок: Summary(numbers=2, names=2, operators=3, ends=1)\n"
        "Помилка для '1 + * 2': unexpected token at 4\n"
        "Помилка для '1 +': unexpected end at 3\n"
        "Помилка для '3 $ 4': unexpected '$' at 2",
        code,
    ),
    Paragraph("4. Висновки", h1),
    P("Під час виконання лабораторної роботи № 8 (Варіант 11: Токени лексичного аналізатора) було "
      "закріплено практичні навички моделювання алгебраїчних типів даних у Python."),
    L("Змодельовано ADT токенів як суму чотирьох незмінних dataclass-вузлів (Union/TypeAlias)."),
    L("Використано Literal для обмеженого набору операторів і видів токенів."),
    L("Описано структурний контракт HasPosition через Protocol, що працює і для типів, які його явно не успадковують."),
    L("Застосовано структурний pattern matching (match/case) для класифікації, рендеру, перевірки синтаксису "
      "та обходу рекурсивного дерева токенів."),
    L("Основну логіку реалізовано чистими функціями без мутації вхідних даних."),
    L("Проєкт структуровано за вимогами (model, evaluator, pretty, main, tests, mypy.ini, README.md), "
      "написано pytest-тести та налаштовано mypy у строгому режимі."),
]

SimpleDocTemplate(
    str(HERE / "report.pdf"), pagesize=A4, leftMargin=2.5 * cm, rightMargin=1.5 * cm,
    topMargin=2 * cm, bottomMargin=2 * cm, title="Звіт 8 — Варіант 11", author="МАГОРА Максим",
).build(s)
print("OK")
