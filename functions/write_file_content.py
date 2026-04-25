# write_file_content.py

"""Write or overwrite a file inside the sandbox."""

import os
from google.genai import types


def write_file(working_directory: str, file_path: str, content: str) -> str:
    """
    Write `content` to `file_path` inside the working directory, creating
    parent directories as needed. Overwrites any existing file.

    Returns a success message with the character count, or a string starting
    with "Error:" on failure.
    """
    working_dir_abs = os.path.abspath(working_directory)
    target_filepath = os.path.normpath(os.path.join(working_dir_abs, file_path))

    # Sandbox enforcement — same logic as the other file functions.
    if os.path.commonpath([working_dir_abs, target_filepath]) != working_dir_abs:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    # Refuse to clobber a directory with file content.
    if os.path.isdir(target_filepath):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    try:
        # Create any missing parent directories. exist_ok=True means "this
        # is fine if they already exist" rather than raising.
        parent_dir = os.path.dirname(target_filepath)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(target_filepath, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: unable to write to file "{file_path}": {e}'


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description=(
        "Writes content to a file at the given path (relative to the working "
        "directory), creating parent directories as needed. Overwrites any "
        "existing file at that path."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The full content to write to the file.",
            ),
        },
        required=["file_path", "content"],
    ),
)