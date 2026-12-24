import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

from tools import (
    add_assignment,
    add_course,
    add_note,
    get_assignments,
    get_courses,
    get_today,
    get_upcoming_deadlines,
)

load_dotenv()

MODEL = "anthropic:claude-opus-5-6"

TOOLS = [
    get_today,
    get_courses,
    get_assignments,
    get_upcoming_deadlines,
    add_course,
    add_assignment,
    add_note,
]

SYSTEM_PROMPT = """You are a course management assistant for a student.
You help the student keep track of courses, assignments, due dates and notes.
Always use the tools to read or change data, and never guess course names or dates.
Never add a course that already exists, and never add an assignment to a course that does not exist.
Answer briefly, in the language of the user."""

REQUESTS = [
    "אילו קורסים אני לומד?",
    "הוסיפו את הקורס אתיקה, מרצה ד״ר דוד שטטר, 2 נק״ז",
    "לקורס אתיקה הוסיפו מטלה 'תרגיל בית 1' לתאריך 15.1, משקל 10",
    "הוסיפו את הקורס אתיקה שוב",
    "לקורס מערכות הפעלה הוסיפו מטלה 'תרגיל 1' לתאריך 20.1, משקל 5",
    "מה צריך להגיש בחודש הקרוב?",
]


def ask(agent, question: str) -> None:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print(f"\n=== {question}")
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            print(f"  {call['name']}({call['args']})")
    print(result["messages"][-1].text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    agent = create_agent(model=MODEL, tools=TOOLS, system_prompt=SYSTEM_PROMPT)
    for question in sys.argv[1:] or REQUESTS:
        ask(agent, question)
