# Course Assistant

A terminal assistant for managing courses, assignments and notes in natural language.
The data is stored in JSON files under `data/`.

## Setup

Requires Python 3.10 or newer and an Anthropic API key.

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
ANTHROPIC_API_KEY=your-key-here
```

## Run

Run the six example requests:

```
python agent.py
```

Run your own requests. Each one is a separate conversation:

```
python agent.py "אילו קורסים אני לומד?"
```

Check the tools without an LLM. The data files are restored at the end:

```
python tools.py
```

## Files

| File | Purpose |
|---|---|
| `tools.py` | Seven tools that read and write the data files |
| `agent.py` | LangChain agent that uses all the tools |
| `manual_loop.py` | Manual tool calling loop, written for the plain functions of stage 2 |
| `data/` | Courses and assignments. `notes.json` is created when a note is added |

`manual_loop.py` runs with the version of `tools.py` from the first commit, before the functions became LangChain tools.
