# calculator/readme

# Calculator

A simple infix-expression calculator built using Boot.dev's instruction and used as a sandbox target for [BambooAI](../README.md).
BambooAI reads, edits, and runs the files in this directory to demonstrate its
function-calling capabilities against a real (if small) Python project.

## What it does

Takes a space-separated arithmetic expression on the command line, evaluates it
using a shunting-yard parser, and prints the result as JSON.

Supported operators: `+`, `-`, `*`, `/` (with standard precedence).

## Usage

```bash
cd calculator
python main.py "3 + 5 * 2"
```

Output:

```json
{
  "expression": "3 + 5 * 2",
  "result": 13
}
```

Tokens must be space-separated (`3 + 5`, not `3+5`).

## Files

- `main.py` — CLI entry point
- `pkg/calculator.py` — the `Calculator` class and shunting-yard evaluator
- `pkg/render.py` — JSON output formatting
- `lorem.txt` — 20,000 characters of *De finibus bonorum et malorum* by Cicero,
  better known as the source of the [lorem ipsum](https://en.wikipedia.org/wiki/Lorem_ipsum)
  placeholder. Used by BambooAI to test file-truncation behavior.