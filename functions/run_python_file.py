# run_python_file.py

"""Execute a Python file inside the sandbox and capture its output."""

import os
import subprocess
from google.genai import types


# Hard cap on subprocess execution time. Prevents infinite loops or hangs
# from blocking the agent indefinitely.
EXECUTION_TIMEOUT_SECONDS = 30


def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None,
) -> str:
    """
    Execute a Python file at `file_path` (relative to the working directory)
    using the system Python interpreter, optionally passing `args` as
    command-line arguments.

    Returns a string containing STDOUT, STDERR, and the exit code if non-zero.
    Bounded by EXECUTION_TIMEOUT_SECONDS to prevent runaway processes.
    """
    working_dir_abs = os.path.abspath(working_directory)
    target_filepath = os.path.normpath(os.path.join(working_dir_abs, file_path))

    # Sandbox enforcement — same pattern as the other file functions.
    if os.path.commonpath([working_dir_abs, target_filepath]) != working_dir_abs:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_filepath):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    # Refuse non-Python files. This is belt-and-suspenders — the model is
    # instructed to only call this on .py files, but defending against a
    # confused model trying to execute /etc/passwd is cheap.
    if not file_path.lower().endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    command = ["python", target_filepath]
    if args:
        command.extend(args)

    try:
        # capture_output=True grabs stdout and stderr; text=True decodes them
        # as strings rather than bytes. cwd pins execution to the absolute
        # sandbox path so relative imports inside the script resolve correctly.
        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=EXECUTION_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f'Error: execution exceeded {EXECUTION_TIMEOUT_SECONDS}s timeout'
    except Exception as e:
        return f'Error: executing Python file: {e}'

    # Assemble the output string. The model finds it easier to parse when
    # stdout and stderr are clearly labeled, and the exit code is only
    # surfaced when it indicates failure (non-zero).
    output_parts = []
    if result.stdout:
        output_parts.append(f'STDOUT:\n{result.stdout}')
    if result.stderr:
        output_parts.append(f'STDERR:\n{result.stderr}')
    if result.returncode != 0:
        output_parts.append(f'Process exited with code {result.returncode}')

    if not output_parts:
        return "No output produced"
    return "\n".join(output_parts)


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=(
        f"Executes a Python file at the given path (relative to the working "
        f"directory) and returns its stdout, stderr, and exit code. "
        f"Execution is capped at {EXECUTION_TIMEOUT_SECONDS} seconds."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of command-line arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)