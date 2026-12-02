"""Демонстраційний запуск: лексер і класифікація токенів."""

from __future__ import annotations

from evaluator import (
    LexError,
    TokenStreamError,
    check_syntax,
    classify,
    last_position,
    operators_in,
    summarize,
    tokenize,
)
from pretty import describe, render_stream, to_source


def main() -> None:
    source = "price * 3 + tax / 2"
    tokens = tokenize(source)
    print(f"Вхід: {source!r}")
    print("Токени:", render_stream(tokens))
    for t in tokens:
        print(f"  {describe(t):<14} -> {classify(t)}")
    check_syntax(tokens)
    print("Синтаксис потоку: OK")
    print("Оператори:", operators_in(tokens))
    print("Остання позиція:", last_position(tokens))
    print("Підсумок:", summarize(tokens))
    print("Відновлено:", to_source(tokens))

    for bad in ("1 + * 2", "1 +", "3 $ 4"):
        try:
            check_syntax(tokenize(bad))
        except (LexError, TokenStreamError) as err:
            print(f"Помилка для {bad!r}: {err}")


if __name__ == "__main__":
    main()
