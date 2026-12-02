from dataclasses import FrozenInstanceError

import pytest

from evaluator import (
    LexError,
    TokenStreamError,
    check_syntax,
    classify,
    classify_all,
    count_kinds,
    depth,
    flatten,
    last_position,
    operators_in,
    parse_op,
    precedence,
    summarize,
    tokenize,
)
from model import (
    EndToken,
    NameToken,
    NumberToken,
    OperatorToken,
    Token,
    TokenTree,
)
from pretty import describe, render, render_stream, to_source


def test_classify_each_variant() -> None:
    assert classify(NumberToken(1, 0)) == "number"
    assert classify(NameToken("x", 0)) == "name"
    assert classify(OperatorToken("+", 0)) == "operator"
    assert classify(EndToken(0)) == "end"


def test_tokenize_basic() -> None:
    assert tokenize("x + 42") == (
        NameToken("x", 0),
        OperatorToken("+", 2),
        NumberToken(42, 4),
        EndToken(6),
    )


def test_tokenize_empty_and_spaces() -> None:
    assert tokenize("") == (EndToken(0),)
    assert tokenize("   ") == (EndToken(3),)


def test_tokenize_all_operators() -> None:
    ops = operators_in(tokenize("1 + 2 - 3 * 4 / 5"))
    assert ops == ("+", "-", "*", "/")


def test_tokenize_unknown_char() -> None:
    with pytest.raises(LexError):
        tokenize("1 $ 2")


def test_classify_all_and_count() -> None:
    tokens = tokenize("a * 2 + b")
    assert classify_all(tokens) == (
        "name",
        "operator",
        "number",
        "operator",
        "name",
        "end",
    )
    assert count_kinds(tokens) == {"number": 1, "name": 2, "operator": 2, "end": 1}


def test_summary() -> None:
    s = summarize(tokenize("a * 2 + b"))
    assert (s.numbers, s.names, s.operators, s.ends) == (1, 2, 2, 1)
    assert s.total == 6


def test_parse_op_and_precedence() -> None:
    assert parse_op("+") == "+"
    assert parse_op("/") == "/"
    assert parse_op("%") is None
    assert precedence("+") == precedence("-") == 1
    assert precedence("*") == precedence("/") == 2


def test_check_syntax_ok() -> None:
    check_syntax(tokenize("x"))
    check_syntax(tokenize("1 + 2 * y"))


@pytest.mark.parametrize("src", ["", "1 +", "+ 1", "1 2", "1 + * 2", "a b + c"])
def test_check_syntax_errors(src: str) -> None:
    with pytest.raises(TokenStreamError):
        check_syntax(tokenize(src))


def test_check_syntax_requires_end_and_nonempty() -> None:
    with pytest.raises(TokenStreamError):
        check_syntax(())
    with pytest.raises(TokenStreamError):
        check_syntax((NumberToken(1, 0),))
    with pytest.raises(TokenStreamError):
        check_syntax((NumberToken(1, 0), EndToken(1), EndToken(2)))


class Marker:
    """Не токен, але має pos — підходить під Protocol HasPosition."""

    def __init__(self, pos: int) -> None:
        self.pos = pos


def test_protocol_has_position() -> None:
    assert last_position(tokenize("1 + 2")) == 5
    assert last_position([Marker(3), Marker(9)]) == 9
    assert last_position([]) == -1


def test_nested_token_tree() -> None:
    a, b, c = NumberToken(1, 0), OperatorToken("+", 2), NameToken("x", 4)
    tree: TokenTree = (a, (b, (c,)), ())
    assert flatten(tree) == (a, b, c)
    assert depth(tree) == 3
    assert depth(a) == 0
    assert flatten(a) == (a,)
    assert depth(()) == 1


def test_render_and_describe() -> None:
    assert render(NumberToken(7, 0)) == "NUM(7)"
    assert render(NameToken("x", 0)) == "NAME(x)"
    assert render(OperatorToken("*", 0)) == "OP(*)"
    assert render(EndToken(0)) == "END"
    assert describe(NumberToken(42, 5)) == "NUM(42)@5"
    assert render_stream(tokenize("a+1")) == "NAME(a) OP(+) NUM(1) END"


def test_to_source_roundtrip() -> None:
    assert to_source(tokenize("a*  2+b")) == "a * 2 + b"


def test_immutability_and_no_mutation() -> None:
    t = NumberToken(1, 0)
    with pytest.raises(FrozenInstanceError):
        t.value = 2  # type: ignore[misc]
    tokens: tuple[Token, ...] = tokenize("1 + 2")
    snapshot = tuple(tokens)
    count_kinds(tokens)
    check_syntax(tokens)
    assert tokens == snapshot
