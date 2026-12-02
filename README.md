# Лабораторна робота №8 — Алгебраїчні типи даних «по-Python'івськи»

**Варіант 11:** токени лексичного аналізатора.
Студент: МАГОРА Максим, ФеП-23. Дисципліна: «Функціональне програмування».

## Модель

```
Token = NumberToken | NameToken | OperatorToken | EndToken
```

- Усі вузли — `@dataclass(frozen=True)` (незмінні), кожен має поле `pos`.
- `Op = Literal["+", "-", "*", "/"]`, `TokenKind = Literal["number", "name", "operator", "end"]`.
- `HasPosition` — `typing.Protocol` для будь-яких об'єктів із позицією `pos`.
- `TokenTree` — рекурсивний псевдонім для вкладених кортежів токенів.

## Структура

| Файл | Призначення |
| --- | --- |
| `model.py` | ADT, `Literal`, `Protocol`, `TypeAlias` |
| `evaluator.py` | `tokenize`, `classify`, `check_syntax`, `count_kinds`, `flatten`, `depth`, ... (чисті функції, `match/case`) |
| `pretty.py` | `render`, `describe`, `render_stream`, `to_source` |
| `main.py` | демонстраційний запуск |
| `tests/test_tokens.py` | pytest-тести |
| `mypy.ini`, `pyproject.toml` | налаштування mypy (strict) і pytest |
| `report/report.pdf` | звіт |

## Запуск

Потрібен Python ≥ 3.10.

```bash
python -m pip install mypy pytest
python main.py
pytest -q
mypy --strict .
```

## Приклад

```python
>>> from evaluator import tokenize, classify
>>> tokenize("x + 42")
(NameToken(name='x', pos=0), OperatorToken(op='+', pos=2), NumberToken(value=42, pos=4), EndToken(pos=6))
>>> [classify(t) for t in tokenize("x + 42")]
['name', 'operator', 'number', 'end']
```

## Скріншоти для звіту (необов'язково)

Покладіть `report/pytest.png` і `report/mypy.png` та виконайте
`python report/build_report.py` — вони підставляться у розділ «Результати тестування».
