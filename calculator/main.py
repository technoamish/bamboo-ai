# calculator/main.py

"""CLI entry point for the calculator sandbox app."""

import sys

from pkg.calculator import Calculator
from pkg.render import format_json_output


def main() -> None:
    calculator = Calculator()

    # No expression provided — print usage and exit cleanly.
    if len(sys.argv) <= 1:
        print("Calculator App")
        print('Usage: python main.py "<expression>"')
        print('Example: python main.py "3 + 5"')
        return

    expression = " ".join(sys.argv[1:])

    try:
        result = calculator.evaluate(expression)
    except ValueError as e:
        # The evaluator raises ValueError for malformed expressions
        # (bad tokens, missing operands, etc.). Surface it and exit non-zero
        # so shell pipelines and BambooAI's run_python_file can detect failure.
        print(f"Error: {e}")
        sys.exit(1)

    if result is None:
        print("Error: Expression is empty or contains only whitespace.")
        sys.exit(1)

    print(format_json_output(expression, result))


if __name__ == "__main__":
    main()