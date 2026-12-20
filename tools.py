import json
from datetime import date, datetime, timedelta
from pathlib import Path

from langchain.tools import tool

# paths are built from this file's location, so it works from any folder
DATA_DIR = Path(__file__).parent / "data"
COURSES_FILE = DATA_DIR / "courses.json"
ASSIGNMENTS_FILE = DATA_DIR / "assignments.json"
NOTES_FILE = DATA_DIR / "notes.json"


def load(path):
    # notes.json does not exist until the first note, so return empty list
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, items):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def course_exists(course_name):
    # exact match only, no partial match
    return any(c["name"] == course_name for c in load(COURSES_FILE))


# Every tool returns a message string on error and does not raise,
# so the agent can read it and explain to the user.

@tool
def get_today() -> str:
    """Get today's date (YYYY-MM-DD). Use it when the user gives a date without
    a year, or says things like "this month" or "next week". The model does not
    know the current date by itself."""
    return date.today().isoformat()


@tool
def get_courses() -> list:
    """Get all the courses (name, lecturer, credits). Use it when the user asks
    about his courses, or to find the exact course name before adding an
    assignment or a note."""
    return load(COURSES_FILE)


@tool
def get_assignments(course_name: str) -> list | str:
    """Get the assignments of one course (title, due date, weight). Use it when
    the user asks what is due in a specific course. Needs the exact course
    name, so call get_courses first if you are not sure."""
    if not course_exists(course_name):
        return f"Error: course '{course_name}' does not exist."
    return [a for a in load(ASSIGNMENTS_FILE) if a["course"] == course_name]


@tool
def get_upcoming_deadlines(days: int) -> list:
    """Get all assignments from all courses that are due in the next `days`
    days, sorted by date. Use it for questions like "what do I need to submit
    this month" (days=30)."""
    today = date.today()
    last_day = today + timedelta(days=days)
    result = []
    for a in load(ASSIGNMENTS_FILE):
        due = date.fromisoformat(a["due"])
        if today <= due <= last_day:
            result.append(a)
    return sorted(result, key=lambda a: a["due"])


@tool
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Add a new course. Use it only when the user asks to add a course.
    If a course with the same name already exists it is rejected."""
    courses = load(COURSES_FILE)
    # the check is here (and not only in the prompt) so it runs every time
    if course_exists(name):
        return f"Error: course '{name}' already exists, nothing was added."
    courses.append({"name": name, "lecturer": lecturer, "credits": credits})
    save(COURSES_FILE, courses)
    return f"Course '{name}' was added."


@tool
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Add an assignment to an existing course. Use it when the user asks to add
    homework / an exam / an assignment. course_name must be the exact name of
    an existing course. due_date must be a full YYYY-MM-DD date, so if the user
    did not say the year, call get_today first. weight is the percent of the
    final grade."""
    if not course_exists(course_name):
        return f"Error: course '{course_name}' does not exist, nothing was added."
    try:
        datetime.strptime(due_date, "%Y-%m-%d")
    except ValueError:
        return f"Error: '{due_date}' is not a YYYY-MM-DD date, nothing was added."
    assignments = load(ASSIGNMENTS_FILE)
    assignments.append(
        {"course": course_name, "title": title, "due": due_date, "weight": weight}
    )
    save(ASSIGNMENTS_FILE, assignments)
    return f"Assignment '{title}' was added to '{course_name}' for {due_date}."


@tool
def add_note(course_name: str, note: str) -> str:
    """Save a short note on an existing course. Use it when the user asks to
    remember or write down something about a course."""
    if not course_exists(course_name):
        return f"Error: course '{course_name}' does not exist, no note was saved."
    notes = load(NOTES_FILE)
    notes.append({"course": course_name, "note": note})
    save(NOTES_FILE, notes)
    return f"Note saved for '{course_name}'."


if __name__ == "__main__":
    # quick manual test. A @tool is called with .invoke and a dict
    print(get_today.invoke({}))
    print(get_courses.invoke({}))
    print(add_course.invoke({"name": "Test Course", "lecturer": "Dr. Test", "credits": 2}))
    print(add_course.invoke({"name": "Test Course", "lecturer": "Dr. Test", "credits": 2}))  # duplicate
    print(get_courses.invoke({}))  # read it back
    print(get_assignments.invoke({"course_name": "No Such Course"}))
    print(add_assignment.invoke({"course_name": "Test Course", "title": "HW", "due_date": "2027-02-01", "weight": 5}))
    print(add_assignment.invoke({"course_name": "Nope", "title": "HW", "due_date": "2027-02-01", "weight": 5}))
    print(get_assignments.invoke({"course_name": "Test Course"}))
    print(get_upcoming_deadlines.invoke({"days": 60}))
    print(add_note.invoke({"course_name": "Test Course", "note": "bring a laptop"}))
