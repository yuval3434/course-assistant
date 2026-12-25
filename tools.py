import json
from datetime import date, timedelta
from pathlib import Path

from langchain.tools import tool

DATA_DIR = Path(__file__).parent / "data"
COURSES_FILE = DATA_DIR / "courses.json"
ASSIGNMENTS_FILE = DATA_DIR / "assignments.json"
NOTES_FILE = DATA_DIR / "notes.json"


def load(path: Path) -> list:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, items: list) -> None:
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


@tool
def get_today() -> str:
    """Return today's date as YYYY-MM-DD.

    Use this before handling any relative date ("next week") or a date without a year.
    """
    return date.today().isoformat()


@tool
def get_courses() -> list:
    """Return all the courses with their lecturer and credits.

    Use this when the user asks about their courses, or to find the exact name
    of a course before calling a tool that needs a course name.
    """
    return load(COURSES_FILE)


@tool
def get_assignments(course_name: str) -> list | str:
    """Return the assignments of one course, with due dates and weights.

    Use this when the user asks about the assignments of a specific course.
    course_name must be the exact name as returned by get_courses.
    """
    found = [a for a in load(ASSIGNMENTS_FILE) if a["course"] == course_name]
    if not found:
        return f"No assignments found for course '{course_name}'."
    return found


@tool
def get_upcoming_deadlines(days: int) -> list | str:
    """Return the assignments of all courses due within the next given number of days.

    Use this when the user asks what is due soon, this week or this month.
    """
    if days < 0:
        return "Error: days must be 0 or more."
    today = date.today()
    last_day = today + timedelta(days=days)
    found = [
        a for a in load(ASSIGNMENTS_FILE)
        if today <= date.fromisoformat(a["due"]) <= last_day
    ]
    if not found:
        return f"No assignments are due in the next {days} days."
    return sorted(found, key=lambda a: a["due"])


@tool
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Add a new course to the course list.

    Use this when the user asks to add or register a course.
    """
    if not name.strip():
        return "Error: course name cannot be empty."
    if credits < 0:
        return "Error: credits cannot be negative."
    courses = load(COURSES_FILE)
    if any(course["name"] == name for course in courses):
        return f"Error: course '{name}' already exists. Nothing was added."
    courses.append({"name": name, "lecturer": lecturer, "credits": credits})
    save(COURSES_FILE, courses)
    return f"Course '{name}' was added."


@tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Add an assignment to a course.

    Use this when the user asks to add homework, an exercise or a project to a course.
    course_name must be the exact name as returned by get_courses.
    due_date must be in YYYY-MM-DD format. If the user gave no year, call get_today first.
    weight is the percentage of the final grade.
    """
    try:
        due = date.fromisoformat(due_date).isoformat()
    except ValueError:
        return f"Error: '{due_date}' is not a valid date. Use YYYY-MM-DD."
    if not 0 <= weight <= 100:
        return "Error: weight must be between 0 and 100."
    if not any(course["name"] == course_name for course in load(COURSES_FILE)):
        return f"Error: course '{course_name}' does not exist. Nothing was added."
    assignments = load(ASSIGNMENTS_FILE)
    assignments.append({"course": course_name, "title": title, "due": due, "weight": weight})
    save(ASSIGNMENTS_FILE, assignments)
    return f"Assignment '{title}' was added to '{course_name}', due {due}."


@tool
def add_note(course_name: str, note: str) -> str:
    """Save a free text note about a course.

    Use this when the user wants to remember something about a course
    that is not an assignment.
    """
    notes = load(NOTES_FILE)
    notes.append({"course": course_name, "note": note, "created": date.today().isoformat()})
    save(NOTES_FILE, notes)
    return f"Note was saved for '{course_name}'."


if __name__ == "__main__":
    originals = {
        path: path.read_bytes() if path.exists() else None
        for path in (COURSES_FILE, ASSIGNMENTS_FILE, NOTES_FILE)
    }
    try:
        today = get_today.invoke({})
        print(today)
        print(add_course.invoke({"name": "Test Course", "lecturer": "Test Lecturer", "credits": 2}))
        print(add_course.invoke({"name": "Test Course", "lecturer": "Test Lecturer", "credits": 2}))
        print(get_courses.invoke({}))
        print(add_assignment.invoke({
            "course_name": "Test Course", "title": "Test Exercise", "due_date": today, "weight": 10,
        }))
        print(get_assignments.invoke({"course_name": "Test Course"}))
        print(get_upcoming_deadlines.invoke({"days": 30}))
        print(add_note.invoke({"course_name": "Test Course", "note": "Test note"}))
        print(load(NOTES_FILE))
        print(get_assignments.invoke({"course_name": "No Such Course"}))
        print(add_assignment.invoke({
            "course_name": "No Such Course", "title": "Test Exercise", "due_date": today, "weight": 10,
        }))
        print(add_assignment.invoke({
            "course_name": "Test Course", "title": "Bad Date", "due_date": "15.1", "weight": 10,
        }))
    finally:
        for path, content in originals.items():
            if content is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(content)
