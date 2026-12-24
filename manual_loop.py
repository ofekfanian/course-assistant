import anthropic
from dotenv import load_dotenv

from tools import get_assignments, get_courses, get_today

load_dotenv()  # without this the API key is not found

MODEL = "claude-sonnet-4-6"
client = anthropic.Anthropic()

# the schema of the tools, written by hand
tools = [
    {
        "name": "get_today",
        "description": "Get today's date as YYYY-MM-DD.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_courses",
        "description": "Get all the courses (name, lecturer, credits).",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_assignments",
        "description": "Get the assignments (title, due date, weight) of one course.",
        "input_schema": {
            "type": "object",
            "properties": {"course_name": {"type": "string", "description": "Exact course name"}},
            "required": ["course_name"],
        },
    },
]

# tool name -> the real function (they are @tool objects now, so we use .invoke)
functions = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}


def run(question):
    print("\n===", question)
    messages = [{"role": "user", "content": question}]
    calls = 0
    total_tokens = 0

    while True:
        response = client.messages.create(
            model=MODEL, max_tokens=1024, tools=tools, messages=messages
        )
        calls += 1
        total_tokens += response.usage.input_tokens
        asked = [b.name for b in response.content if b.type == "tool_use"]
        print(f"call {calls}: stop_reason={response.stop_reason}, tools={asked}, "
              f"input_tokens={response.usage.input_tokens}")

        # no tool requested -> this is the final answer
        if response.stop_reason != "tool_use":
            print("Answer:", "".join(b.text for b in response.content if b.type == "text"))
            break

        # save the model's turn, then run every tool it asked for
        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output = functions[block.name].invoke(block.input)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(output),
                })
        # tool results go back as a user message, then we loop again
        messages.append({"role": "user", "content": results})

    print(f"TOTAL: {calls} LLM calls, {total_tokens} input tokens")


if __name__ == "__main__":
    run("אילו קורסים אני לומד?")
    run("כמה מטלות יש לי בסך הכול, בכל הקורסים?")
