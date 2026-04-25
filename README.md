# BambooAI


## What is BambooAI?

BambooAI is a toy version of [Claude Code](https://claude.com/product/claude-code) built on Google's [Gemini API](https://ai.google.dev/gemini-api/docs). The name honors Sue Burke's *Semiosis* trilogy, which features my favorite fictional version of non-human intelligence — a rainbow bamboo plant named Stevland.


## What can BambooAI do?

BambooAI is a CLI tool that accepts a natural-language coding task and runs an **agentic loop** against the Gemini API. Given a prompt, the model can chain together calls to a set of sandboxed functions until it's gathered enough context to answer or take action. Currently it can:

- Scan files in a directory
- Read a file's contents (capped at 10,000 characters to bound token usage)
- Overwrite a file's contents
- Run a Python file and capture the output

All function calls are constrained to a working directory with path-traversal protection, so the model can't read or modify anything outside the sandbox. The loop is bounded at 20 iterations to prevent runaway costs.

The most interesting part of the build was the system-prompt and tool-schema design — shaping *what* the model is allowed to do and *how* it decides which tool to reach for. Each function is registered with a JSON-schema declaration that tells Gemini the argument shape; the model picks tools based on those schemas, and a dispatcher in `call_function.py` maps the name back to the actual Python callable.


## Why did I make BambooAI?

This was a learning project from Boot.dev's Python AI course, which I highly recommend alongside their other offerings. Some of what I picked up while building it:

- How to structure a multi-directory Python project
- How to use the Gemini API and its function-calling features
- A better understanding of how AI tools actually work under the hood — agent loops, tool dispatch, message history, token budgets
- How to design a sandboxed execution environment with explicit guardrails
- Iterative debugging and code refinement using AI assistance


## How do I run BambooAI?

You'll need:

- Python 3.10+
- The [uv](https://docs.astral.sh/uv/) project/package manager
- A Unix-like shell (I built this in WSL on Windows)
- A Gemini API key — the free tier works for casual use, but you'll want a paid model if you're poking at it regularly

### Setup

```bash
git clone https://github.com/technoamish/bamboo-ai.git
cd bambooai
cp .env.example .env
# then edit .env and paste in your Gemini API key
uv sync
```

### Run it

```bash
uv run main.py "your query here"
```

For verbose output (token counts, function-call arguments, raw tool results):

```bash
uv run main.py "your query here" --verbose
```

### Example

```bash
$ uv run main.py "what's in main.py and what does it do?"
Hello from BambooAI!
 - Calling function: get_file_content
Response:
main.py is the entry point for BambooAI. It loads the Gemini API key from
a .env file, parses CLI arguments, and runs an agent loop that lets the
model chain function calls until it produces a final text response...
```

BambooAI shows you the steps it's taking, then provides a response or takes the requested action.


## Roadmap

- Multi-turn conversation across CLI invocations (persisted history)
- Web search as a tool
- Smarter file editing (diffs/patches instead of full overwrites)
- Configurable iteration cap and sandbox directory
- Test coverage for the function dispatcher and path-validation logic


## Limitations

- Single-shot per invocation — no conversation memory between runs
- Hard cap of 20 agent loop iterations
- Sandboxed to one working directory; no multi-repo awareness
- File reads truncate at 10,000 characters


## Acknowledgments

Shoutout to [Lane Wagner](https://www.boot.dev) and the team at [Boot.dev](https://boot.dev), and to Sue Burke, author of the [Semiosis trilogy](https://semiosispax.com).

Feedback and suggestions welcome; feel free to open an issue or PR.

— Kyle


## License

MIT