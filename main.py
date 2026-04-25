# main.py
"""
BambooAI — a Gemini-powered CLI coding agent.

Reads a prompt from the command line, then runs an agent loop:
    1. Send the conversation to Gemini.
    2. If the model returns plain text, print it and exit.
    3. If the model requests function calls, execute them, feed the
       results back into the conversation, and repeat — up to a
       hard cap of MAX_ITERATIONS turns.
"""

import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.prompts import SYSTEM_PROMPT
from functions.call_function import available_functions, call_function


# --- configuration ----------------------------------------------------------

MODEL = "gemini-2.5-flash" # I'm using this model because it's lightweight and freemium
MAX_ITERATIONS = 20  # caps the agent loop so a confused model can't run away


# --- helpers ----------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    """Parse CLI arguments: a required user prompt and an optional --verbose flag."""
    parser = argparse.ArgumentParser(
        prog="bamboo-ai",
        description="A toy coding agent that runs against the Gemini API.",
    )
    parser.add_argument("user_prompt", type=str, help="The task or question for the agent.")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print token counts, function-call arguments, and tool results.",
    )
    return parser.parse_args()


def build_client() -> genai.Client:
    """Load the API key from .env and return an authenticated Gemini client."""
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable wasn't found.")
    return genai.Client(api_key=api_key)


def extract_tool_response_part(tool_response_content: types.Content) -> types.Part:
    """
    Pull the function-response Part out of what call_function returned, validating
    the shape along the way. Raises RuntimeError if anything is missing; these
    failures point to a bug in call_function or an SDK contract change, not user error.
    """
    if not tool_response_content.parts:
        raise RuntimeError("call_function returned a Content with no parts.")

    part = tool_response_content.parts[0]
    if part.function_response is None:
        raise RuntimeError("Tool response part is missing a function_response.")
    if part.function_response.response is None:
        raise RuntimeError("Tool response payload (.response) is None.")

    return part


def print_token_usage(args: argparse.Namespace, response: types.GenerateContentResponse) -> None:
    """Verbose-only: surface token accounting so we can keep an eye on cost."""
    if not args.verbose:
        return
    usage = response.usage_metadata
    print(f"User prompt: {args.user_prompt}")
    print(f"Prompt tokens: {usage.prompt_token_count}")
    print(f"Response tokens: {usage.candidates_token_count}")


# --- agent loop -------------------------------------------------------------

def run_agent_loop(client: genai.Client, args: argparse.Namespace) -> None:
    """
    Run the multi-turn agent loop until the model returns plain text
    or we hit MAX_ITERATIONS.
    """
    # Conversation history. Each turn we may append: (a) the model's own response
    # content (so it has memory of what it said) and (b) tool-response parts
    # wrapped as user-role content (so it sees what its function calls returned).
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    for _ in range(MAX_ITERATIONS):
        response = client.models.generate_content(
            model=MODEL,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=SYSTEM_PROMPT,
            ),
        )

        # Persist the model's turn into history so future iterations can reference it
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        if not response.usage_metadata:
            raise RuntimeError("No usage metadata in API response.")
        print_token_usage(args, response)

        # Terminal state: model produced a text answer instead of another tool call
        if not response.function_calls:
            print("Response:")
            print(response.text)
            return

        # Otherwise, dispatch each requested function call and collect the response parts
        tool_response_parts: list[types.Part] = []
        for function_call in response.function_calls:
            tool_response_content = call_function(function_call, verbose=args.verbose)
            part = extract_tool_response_part(tool_response_content)
            tool_response_parts.append(part)

            if args.verbose:
                print(f"-> {part.function_response.response}")

        # Tool results go back as a single user-role message (Gemini's convention)
        # OpenAI uses role="tool", but Gemini wants user-role content with
        # function_response Parts
        messages.append(types.Content(role="user", parts=tool_response_parts))


    # Loop fell through without a text response, it means something's stuck.
    print(f"Hit max iterations ({MAX_ITERATIONS}) without a final response.")
    sys.exit(1)


# --- entry point ------------------------------------------------------------

def main() -> None:
    args = parse_args()
    client = build_client()
    run_agent_loop(client, args)


if __name__ == "__main__":
    main()