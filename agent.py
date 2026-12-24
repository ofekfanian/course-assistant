import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

from tools import (add_assignment, add_course, add_note, get_assignments,
                   get_courses, get_today, get_upcoming_deadlines)

load_dotenv()

MODEL = "anthropic:claude-sonnet-4-6"

SYSTEM_PROMPT = """You are an assistant that helps a student manage courses, assignments and notes.
Use your tools for everything, do not guess.
- If a date has no year, call get_today first and use the next upcoming date.
- Use the exact course name from get_courses when adding an assignment or a note.
- Do not add a course that already exists, and do not add an assignment to a course that does not exist.
- If a tool returns an error, tell the user what happened. Do not say it was added.
Answer in the same language as the user."""

tools = [get_today, get_courses, get_assignments, get_upcoming_deadlines,
         add_course, add_assignment, add_note]

agent = create_agent(MODEL, tools=tools, system_prompt=SYSTEM_PROMPT)

requests = [
    "אילו קורסים אני לומד?",
    "הוסיפו את הקורס אתיקה, מרצה ד״ר דוד שטטר, 2 נק״ז",
    "לקורס אתיקה הוסיפו מטלה 'תרגיל בית 1' לתאריך 15.1, משקל 10",
    "הוסיפו את הקורס אתיקה שוב",
    "לקורס מערכות הפעלה הוסיפו מטלה 'תרגיל 1' לתאריך 20.1, משקל 5",
    "מה צריך להגיש בחודש הקרוב?",
]


def ask(text):
    print("\n===", text)
    result = agent.invoke({"messages": [{"role": "user", "content": text}]})
    # tool_calls sit on the AI messages, in the order they happened
    order = []
    for m in result["messages"]:
        for call in getattr(m, "tool_calls", []):
            order.append(call["name"])
    llm_calls = len([m for m in result["messages"] if m.type == "ai"])
    print("Tools in order:", order, "| LLM calls:", llm_calls)
    print("Answer:", result["messages"][-1].text)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "followup":
        # stage 6: two separate invokes, the agent has no memory between them
        ask("מה המטלות בקורס AI-Driven Programming?")
        ask("ומתי צריך להגיש את הראשונה?")
    else:
        for r in requests:
            ask(r)
