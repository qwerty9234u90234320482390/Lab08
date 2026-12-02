"""ADT токенів лексичного аналізатора (варіант 11).

Token = NumberToken | NameToken | OperatorToken | EndToken
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal, Protocol, TypeAlias

# Обмежений набір арифметичних операторів.
Op: TypeAlias = Literal["+", "-", "*", "/"]

# Обмежений набір «видів» токенів (результат класифікації).
TokenKind: TypeAlias = Literal["number", "name", "operator", "end"]

KINDS: Final[tuple[TokenKind, ...]] = ("number", "name", "operator", "end")


@dataclass(frozen=True)
class NumberToken:
    value: int
    pos: int


@dataclass(frozen=True)
class NameToken:
    name: str
    pos: int


@dataclass(frozen=True)
class OperatorToken:
    op: Op
    pos: int


@dataclass(frozen=True)
class EndToken:
    pos: int


# Сума варіантів (sum type).
Token: TypeAlias = NumberToken | NameToken | OperatorToken | EndToken

# Рекурсивний псевдонім: токен або (вкладений) кортеж дерев токенів.
TokenTree: TypeAlias = "Token | tuple[TokenTree, ...]"


class HasPosition(Protocol):
    """Структурний контракт: будь-який об'єкт із (лише для читання) позицією."""

    @property
    def pos(self) -> int: ...
