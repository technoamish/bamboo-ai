# calculator/pkg/calculator.py

"""Infix expression evaluator using the shunting-yard algorithm"""


class Calculator:
    """
    Evaluates space-separated infix arithmetic expressions.

    Supports +, -, *, / with standard precedence. Tokens must be
    whitespace-separated — '3 + 5' works, '3+5' does not.

    Example:
        >>> Calculator().evaluate("3 + 5 * 2")
        13.0
    """

    def __init__(self):
        # Operator implementations. Centralizing them here makes adding new
        # operators (e.g. '%', '**') a one-line change in two dicts.
        self.operators = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b,
        }
        # Higher number = tighter binding. Multiplication and division
        # bind tighter than addition and subtraction.
        self.precedence = {
            "+": 1,
            "-": 1,
            "*": 2,
            "/": 2,
        }

    def evaluate(self, expression):
        """
        Evaluate an infix expression and return the numeric result.

        Returns None for empty or whitespace-only input.
        Raises ValueError on malformed expressions.
        """
        if not expression or expression.isspace():
            return None
        tokens = expression.strip().split()
        return self._evaluate_infix(tokens)

    def _evaluate_infix(self, tokens):
        """
        Run the shunting-yard algorithm over the token list.

        We walk the tokens left-to-right, pushing operands onto `values`
        and operators onto `operators`. Whenever we see an operator whose
        precedence is <= the one already on top of the operator stack,
        we apply the stack-top operator first — that's how precedence
        and left-associativity get enforced.
        """
        values = []
        operators = []

        for token in tokens:
            if token in self.operators:
                # Drain higher- or equal-precedence operators before pushing
                # the new one. This is what makes "1 + 2 * 3" evaluate as
                # 1 + (2 * 3) rather than (1 + 2) * 3.
                while (
                    operators
                    and operators[-1] in self.operators
                    and self.precedence[operators[-1]] >= self.precedence[token]
                ):
                    self._apply_operator(operators, values)
                operators.append(token)
            else:
                try:
                    values.append(float(token))
                except ValueError:
                    raise ValueError(f"invalid token: {token}")

        # No more tokens — flush remaining operators.
        while operators:
            self._apply_operator(operators, values)

        # A well-formed expression collapses to exactly one value at the end.
        if len(values) != 1:
            raise ValueError("invalid expression")

        return values[0]

    def _apply_operator(self, operators, values):
        """Pop the top operator and its two operands, apply, push the result."""
        if not operators:
            return

        operator = operators.pop()
        if len(values) < 2:
            raise ValueError(f"not enough operands for operator {operator}")

        b = values.pop()
        a = values.pop()
        values.append(self.operators[operator](a, b))