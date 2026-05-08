import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

# This removes GOOGLE_API_KEY if it exists,
# so our app uses only GEMINI_API_KEY from the .env file.
os.environ.pop("GOOGLE_API_KEY", None)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing. Please add it to your .env file.")

client = genai.Client(api_key=GEMINI_API_KEY)


def create_fallback_plan(goal, days, daily_time):
    """
    Creates a simple study plan without Gemini.
    This is used if Gemini quota is finished or the API fails.
    """

    tasks = []

    for day in range(1, int(days) + 1):
        tasks.append(
            {
                "day": day,
                "topic": f"{goal} - Basic Practice {day}",
                "task": f"Learn one small concept related to {goal}.",
                "practice": f"Practice for {daily_time} with a simple hands-on example.",
                "output": f"Complete Day {day} notes and one small exercise.",
                "status": "pending",
            }
        )

    return {
        "goal": goal,
        "days": int(days),
        "daily_time": daily_time,
        "tasks": tasks,
        "source": "fallback",
    }


def clean_json_response(text):
    """
    Gemini sometimes returns JSON inside markdown code blocks.
    This function cleans that response before json.loads().
    """

    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "").replace("```", "").strip()
    elif text.startswith("```"):
        text = text.replace("```", "").strip()

    return text


def generate_study_plan(goal, days, daily_time):
    prompt = f"""
You are an AI Study Planner Agent.

Create a practical beginner-friendly study plan.

User goal: {goal}
Duration: {days} days
Daily study time: {daily_time}

Return ONLY valid JSON.
Do not add markdown.
Do not add explanation outside JSON.

Use exactly this structure:

{{
  "goal": "{goal}",
  "days": {days},
  "daily_time": "{daily_time}",
  "tasks": [
    {{
      "day": 1,
      "topic": "Topic name",
      "task": "Main task for the day",
      "practice": "Practice activity",
      "output": "What the learner should complete",
      "status": "pending"
    }}
  ]
}}

Create exactly {days} tasks.
Each task must be beginner-friendly and realistic.
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt,
        )

        text = clean_json_response(response.text)
        return json.loads(text)

    except Exception as error:
        print("Gemini failed. Using fallback plan.")
        print(error)

        return create_fallback_plan(goal, days, daily_time)


def explain_task(task):
    prompt = f"""
You are an AI Study Coach.

Explain today's study task in a simple, beginner-friendly way.

Task details:
Day: {task.get("day")}
Topic: {task.get("topic")}
Task: {task.get("task")}
Practice: {task.get("practice")}
Output: {task.get("output")}

Give the explanation in this format:

1. What this topic means
2. Why it is important
3. How to practice it today
4. A simple example
5. What to complete before marking this task done

Keep the explanation clear and practical.
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt,
        )

        return response.text

    except Exception as error:
        print("Gemini failed while explaining task.")
        print(error)

        return f"""
### Simple Explanation

Today you are working on:

**{task.get("topic")}**

Your main task is:

**{task.get("task")}**

Practice:

**{task.get("practice")}**

Complete this output before marking it done:

**{task.get("output")}**

Take it slowly. Study the topic, do the practice activity, and write a small note about what you learned.
"""


def generate_practice_questions(task):
    prompt = f"""
You are an AI Study Coach.

Create 5 beginner-friendly practice questions for today's study task.

Task details:
Day: {task.get("day")}
Topic: {task.get("topic")}
Task: {task.get("task")}
Practice: {task.get("practice")}
Output: {task.get("output")}

Return the questions in this format:

### Practice Questions

1. Question one
2. Question two
3. Question three
4. Question four
5. Question five

Keep the questions simple and practical.
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt,
        )

        return response.text

    except Exception as error:
        print("Gemini failed while generating practice questions.")
        print(error)

        return f"""
### Practice Questions

1. What is the main idea of **{task.get("topic")}**?
2. Why is this topic important for your learning goal?
3. Can you explain today's task in your own words?
4. What small practice activity did you complete today?
5. What did you learn from today's task?
"""