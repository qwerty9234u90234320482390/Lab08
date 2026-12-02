"""Чисті функції розбору та класифікації токенів через match/case."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Final

from model import (
    KINDS,
    EndToken,
    HasPosition,
    NameToken,
    NumberToken,
    Op,
    OperatorToken,
    Token,
    TokenKind,
    TokenTree,
)


class LexError(ValueError):
    """Невідомий символ у вхідному рядку."""


class TokenStreamError(ValueError):
    """Некоректна послідовність токенів."""


_TOKEN_RE: Final = re.compile(r"\s*(?:(\d+)|([A-Za-z_]\w*)|(\S))")


def parse_op(ch: str) -> Op | None:
    """Перетворює символ на Literal-оператор (або None)."""
    match ch:
        case "+":
            return "+"
        case "-":
            return "-"
        case "*":
            return "*"
        case "/":
            return "/"
        case _:
            return None


def tokenize(source: str) -> tuple[Token, ...]:
    """Лексер: рядок -> незмінний кортеж токенів, що завершується EndToken."""
    tokens: list[Token] = []
    pos = 0
    while (m := _TOKEN_RE.match(source, pos)) is not None:
        number, name, other = m.group(1), m.group(2), m.group(3)
        if number is not None:
            tokens.append(NumberToken(int(number), m.start(1)))
        elif name is not None:
            tokens.append(NameToken(name, m.start(2)))
        else:
            op = parse_op(other)
            if op is None:
                raise LexError(f"unexpected {other!r} at {m.start(3)}")
            tokens.append(OperatorToken(op, m.start(3)))
        pos = m.end()
    tokens.append(EndToken(len(source)))
    return tuple(tokens)


def classify(token: Token) -> TokenKind:
    """Класифікація токена за його варіантом."""
    match token:
        case NumberToken():
            return "number"
        case NameToken():
            return "name"
        case OperatorToken():
            return "operator"
        case EndToken():
            return "end"


def classify_all(tokens: Iterable[Token]) -> tuple[TokenKind, ...]:
    return tuple(classify(t) for t in tokens)


def count_kinds(tokens: Sequence[Token]) -> dict[TokenKind, int]:
    """Скільки токенів кожного виду (без мутації вхідних даних)."""
    kinds = classify_all(tokens)
    return {k: sum(1 for x in kinds if x == k) for k in KINDS}


def precedence(op: Op) -> int:
    """Пріоритет оператора."""
    match op:
        case "+" | "-":
            return 1
        case "*" | "/":
            return 2


def operators_in(tokens: Iterable[Token]) -> tuple[Op, ...]:
    """Усі оператори потоку в порядку появи."""
    found: list[Op] = []
    for t in tokens:
        match t:
            case OperatorToken(op=o):
                found.append(o)
            case _:
                pass
    return tuple(found)


def check_syntax(tokens: Sequence[Token]) -> None:
    """Перевіряє, що потік має вигляд: операнд (оператор операнд)* END.

    Операнд — NumberToken або NameToken. Кидає TokenStreamError.
    """
    if not tokens:
        raise TokenStreamError("empty token stream")
    *body, last = tokens
    match last:
        case EndToken():
            pass
        case _:
            raise TokenStreamError(f"stream must end with END at {last.pos}")
    expect_operand = True
    for tok in body:
        match tok:
            case NumberToken() | NameToken() if expect_operand:
                expect_operand = False
            case OperatorToken() if not expect_operand:
                expect_operand = True
            case _:
                raise TokenStreamError(f"unexpected token at {tok.pos}")
    if expect_operand:
        raise TokenStreamError(f"unexpected end at {last.pos}")


def last_position(items: Iterable[HasPosition]) -> int:
    """Найбільша позиція серед об'єктів із Protocol HasPosition (-1, якщо порожньо)."""
    return max((i.pos for i in items), default=-1)


def flatten(tree: TokenTree) -> tuple[Token, ...]:
    """Розгортає вкладене дерево токенів у плоский кортеж."""
    match tree:
        case tuple():
            return tuple(t for sub in tree for t in flatten(sub))
        case _:
            return (tree,)


def depth(tree: TokenTree) -> int:
    """Глибина вкладеності дерева токенів (окремий токен має глибину 0)."""
    match tree:
        case tuple():
            return 1 + max((depth(sub) for sub in tree), default=0)
        case _:
            return 0


@dataclass(frozen=True)
class Summary:
    numbers: int
    names: int
    operators: int
    ends: int

    @property
    def total(self) -> int:
        return self.numbers + self.names + self.operators + self.ends


def summarize(tokens: Sequence[Token]) -> Summary:
    c = count_kinds(tokens)
    return Summary(c["number"], c["name"], c["operator"], c["end"])
