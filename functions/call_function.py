# call_function.py

"""
Dispatch table for the agent's tool calls.

The agent loop in main.py hands us a Gemini FunctionCall describing what the
model wants to invoke. We map the name to the actual Python callable, inject
the working directory (so the model can never access outside the sandbox),
execute, and wrap the result in a Content suitable for feeding back into
the conversation.
"""

from google.genai import types

from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file_content import write_file, schema_write_file


# The sandbox the agent operates on. Hardcoded for now since BambooAI
# is built around the calculator demo; lift this to a CLI argument when
# you want to point it at other directories.
WORKING_DIRECTORY = "./calculator"


# The single Tool we hand to Gemini. function_declarations is the list
# of schemas the model uses to decide what to call and with which arguments.
available_functions = types.Tool(
    function_declarations=[
        schema_get_file_content,
        schema_get_files_info,
        schema_run_python_file,
        schema_write_file,
    ],
)


# Maps the function names that Gemini sees (and uses in its FunctionCall.name)
# to the actual Python callables. Adding a new tool is a two-line change:
# import its function and schema above, register both here and in
# available_functions.
function_registry = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "run_python_file": run_python_file,
    "write_file": write_file,
}


def call_function(function_call, verbose: bool = False) -> types.Content:
    """
    Execute the function the model requested and return its result wrapped
    in a Content suitable for appending to the conversation history.

    On unknown function names or coerced-None names, returns a Content with
    an error response — the model will see the error and (usually) recover.
    """
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")

    # `name` is typed Optional[str] in the SDK. Coercing to "unknown" funnels
    # any malformed call into the registry-miss branch below, which produces
    # a clean error response instead of a TypeError.
    function_name = function_call.name or "unknown"

    if function_name not in function_registry:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # Inject working_directory server-side. The model is told (via the system
    # prompt) that paths are automatically scoped — this is where that promise
    # is kept. Even if the model tried to send working_directory="/", we
    # overwrite it here.
    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = WORKING_DIRECTORY

    function_result = function_registry[function_name](**args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )