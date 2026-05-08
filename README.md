# AI Study Planner Agent

An AI-powered study planning agent built with Python, Streamlit, and Google Gemini API.

This app helps users create personalized day-by-day study plans, track progress, get the next recommended task, explain the current task, and generate practice questions.

---

## Features

- Create a personalized study plan based on:
  - Learning goal
  - Number of days
  - Daily study time
- Save study plans locally
- Track each task as pending or completed
- Show overall progress summary
- Recommend the next pending task
- Explain today's task using AI
- Generate practice questions for the current task
- Delete saved study plans
- Use a fallback planner if Gemini API quota is unavailable

---

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- JSON file storage
- python-dotenv

---

## Project Structure

```text
study_planner_agent/
│
├── app.py                  # Main Streamlit app
├── agent.py                # Gemini AI logic and fallback planner
├── storage.py              # Save, load, delete, and progress tracking logic
├── requirements.txt        # Python dependencies
├── .env                    # API key file, not uploaded to GitHub
├── .gitignore              # Files/folders ignored by Git
├── README.md               # Project documentation
└── data/
    └── plans.json          # Local saved study plans