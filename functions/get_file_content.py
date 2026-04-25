# get_file_content.py

"""Read a file from inside the sandbox, truncated at MAX_CHARS."""

import os
from google.genai import types


# Module-level cap so write-side code, tests, and the schema description
# all reference the same number. Bumping the limit is a one-line change.
MAX_CHARS = 10000


def get_file_content(working_directory: str, file_path: str) -> str:
    """
    Read up to MAX_CHARS characters from a file inside the working directory.

    Returns the file contents as a string, with a truncation marker appended
    if the file was longer than MAX_CHARS. On any error (path traversal,
    missing file, IO failure), returns a string starting with "Error:" so
    the calling agent can recognize it.
    """
    # Resolve everything to absolute, normalized paths so we can do a clean
    # commonpath comparison. normpath collapses ../ and other tricks.
    working_dir_abs = os.path.abspath(working_directory)
    target_filepath = os.path.normpath(os.path.join(working_dir_abs, file_path))

    # Sandbox enforcement: if the resolved target isn't inside the working
    # directory, refuse. This is the one piece of security-critical logic
    # in this file — every escape attempt (absolute paths, ../ traversal)
    # bottoms out here.
    if os.path.commonpath([working_dir_abs, target_filepath]) != working_dir_abs:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_filepath):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(target_filepath, "r") as f:
            content = f.read(MAX_CHARS)
            # Read one more byte to detect truncation. If anything comes back,
            # the file was longer than MAX_CHARS and we tag the output.
            if f.read(1):
                content += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f'Error: unable to read file "{file_path}": {e}'


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=(
        f"Reads a file at the given path (relative to the working directory) "
        f"and returns its contents as a string, truncated at {MAX_CHARS} characters."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)