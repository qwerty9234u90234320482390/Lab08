"""Текстове представлення токенів."""

from __future__ import annotations

from collections.abc import Iterable

from model import EndToken, NameToken, NumberToken, OperatorToken, Token


def render(token: Token) -> str:
    match token:
        case NumberToken(value=v):
            return f"NUM({v})"
        case NameToken(name=n):
            return f"NAME({n})"
        case OperatorToken(op=o):
            return f"OP({o})"
        case EndToken():
            return "END"


def describe(token: Token) -> str:
    """Токен разом з позицією: ``NUM(42)@5``."""
    return f"{render(token)}@{token.pos}"


def render_stream(tokens: Iterable[Token]) -> str:
    return " ".join(render(t) for t in tokens)


def to_source(tokens: Iterable[Token]) -> str:
    """Відновлює нормалізований вихідний рядок (EndToken пропускається)."""
    parts: list[str] = []
    for t in tokens:
        match t:
            case NumberToken(value=v):
                parts.append(str(v))
            case NameToken(name=n):
                parts.append(n)
            case OperatorToken(op=o):
                parts.append(o)
            case EndToken():
                pass
    return " ".join(parts)
