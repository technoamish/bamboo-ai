# render.py

"""Output formatting for calculator results."""

import json


def format_json_output(expression: str, result: float, indent: int = 2) -> str:
    """
    Format an evaluation result as a pretty-printed JSON object.

    Whole-number floats are rendered as ints (e.g. 13.0 -> 13) so the output
    looks natural — `"result": 13` rather than `"result": 13.0`.
    """
    # Cast whole-number floats to int for cleaner output.
    if isinstance(result, float) and result.is_integer():
        result_to_dump = int(result)
    else:
        result_to_dump = result

    output_data = {
        "expression": expression,
        "result": result_to_dump,
    }
    return json.dumps(output_data, indent=indent)