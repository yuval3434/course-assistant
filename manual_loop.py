import json
import sys

from anthropic import Anthropic
from dotenv import load_dotenv

from tools import get_assignments, get_courses, get_today

load_dotenv()

MODEL = "claude-opus-5-6"
MAX_ROUNDS = 10

TOOLS = [
    {
        "name": "get_today",
        "description": "Return today's date as YYYY-MM-DD. Use this before handling "
                       "any relative date or a date without a year.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_courses",
        "description": "Return all the courses with their lecturer and credits. Use this when "
                       "the user asks about their courses, or to find the exact name of a course.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_assignments",
        "description": "Return the assignments of one course, with due dates and weights. "
                       "Use this when the user asks about the assignments of a specific course.",
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {
                    "type": "string",
                    "description": "The exact course name as returned by get_courses",
                }
            },
            "required": ["course_name"],
        },
    },
]

TOOL_FUNCTIONS = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}


def run_tool(name: str, arguments: dict) -> str:
    if name not in TOOL_FUNCTIONS:
        return f"Error: unknown tool '{name}'."
    result = TOOL_FUNCTIONS[name](**arguments)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


def ask(client: Anthropic, question: str) -> str:
    messages = [{"role": "user", "content": question}]
    total_tokens = 0
    used_tools = []

    for round_number in range(1, MAX_ROUNDS + 1):
        response = client.messages.create(
            model=MODEL, max_tokens=16000, tools=TOOLS, messages=messages
        )
        calls = [block for block in response.content if block.type == "tool_use"]
        total_tokens += response.usage.input_tokens
        used_tools += [call.name for call in calls]

        print(f"Round {round_number}")
        print(f"  stop_reason: {response.stop_reason}")
        print(f"  tools: {[(call.name, call.input) for call in calls]}")
        print(f"  input tokens: {response.usage.input_tokens}")

        if response.stop_reason != "tool_use":
            print(f"LLM calls: {round_number} | tools: {used_tools} | total input tokens: {total_tokens}")
            return "".join(block.text for block in response.content if block.type == "text")

        messages.append({"role": "assistant", "content": response.content})
        results = [
            {"type": "tool_result", "tool_use_id": call.id, "content": run_tool(call.name, call.input)}
            for call in calls
        ]
        messages.append({"role": "user", "content": results})

    return "Stopped: too many rounds."


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    client = Anthropic()
    for question in ("אילו קורסים אני לומד?", "כמה מטלות יש לי בסך הכול, בכל הקורסים?"):
        print(f"\n=== {question}")
        print(ask(client, question))
