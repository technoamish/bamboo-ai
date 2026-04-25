# get_files_info.py

"""List files and directories inside the sandbox."""

import os
from google.genai import types


def get_files_info(working_directory: str, directory: str = ".") -> str:
    """
    List the contents of `directory` (relative to the working directory),
    including each entry's size in bytes and whether it's a directory.

    Returns a newline-separated string, or an "Error:..." string on failure.
    """
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

    # Sandbox enforcement.
    if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'

    try:
        entries = []
        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            size = os.path.getsize(full_path)
            is_dir = os.path.isdir(full_path)
            entries.append(f"- {item}: file_size={size} bytes, is_dir={is_dir}")
        return "\n".join(entries)
    except Exception as e:
        return f'Error: Cannot list items in target directory: {e}'


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description=(
        "Lists files and subdirectories at the given path (relative to the "
        "working directory), with each entry's size and directory status. "
        "If no directory is specified, lists the working directory itself."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Directory path to list, relative to the working directory. "
                    "Optional — defaults to the working directory itself."
                ),
            ),
        },
        # `directory` is intentionally not in `required` — the function
        # defaults to "." when omitted.
    ),
)