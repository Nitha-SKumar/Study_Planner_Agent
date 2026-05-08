import streamlit as st
from agent import generate_study_plan, explain_task, generate_practice_questions
from storage import (
    save_plan,
    load_plans,
    mark_task_done,
    get_next_pending_task,
    get_progress_summary,
    delete_plan,
)

st.set_page_config(
    page_title="AI Study Planner Agent",
    page_icon="📚",
    layout="centered",
)

st.title("📚 AI Study Planner Agent")

st.write(
    "This app creates, saves, tracks, explains, and generates practice questions for your day-by-day study plan using Gemini AI."
)

goal = st.text_input("What do you want to learn?")

days = st.number_input(
    "How many days do you want to study?",
    min_value=1,
    max_value=90,
    value=7,
)

daily_time = st.text_input(
    "How much time can you study daily?",
    value="1 hour",
)

if st.button("Create Study Plan"):
    if goal.strip() == "":
        st.warning("Please enter your learning goal.")
    else:
        try:
            with st.spinner("Creating your study plan..."):
                plan_data = generate_study_plan(goal, days, daily_time)

            save_plan(plan_data)

            st.success("Study plan created and saved!")
            st.rerun()

        except Exception as error:
            st.error(f"Something went wrong: {error}")


st.divider()

st.subheader("Progress Summary")

summary = get_progress_summary()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Tasks", summary["total_tasks"])

with col2:
    st.metric("Completed", summary["completed_tasks"])

with col3:
    st.metric("Pending", summary["pending_tasks"])

st.progress(summary["progress_percentage"] / 100)

st.write(f"Overall Progress: **{summary['progress_percentage']}%**")


st.divider()

st.subheader("Next Recommended Task")

next_task_data = get_next_pending_task()

if next_task_data is None:
    st.success("You have no pending tasks.")
else:
    task = next_task_data["task"]

    st.info(f"Goal: {next_task_data['goal']}")
    st.write(f"**Day {task['day']}: {task['topic']}**")
    st.write(f"**Task:** {task['task']}")
    st.write(f"**Practice:** {task['practice']}")
    st.write(f"**Output:** {task['output']}")
    st.write(f"**Status:** {task.get('status', 'pending')}")

    if st.button("Explain Today's Task"):
        with st.spinner("Explaining today's task..."):
            explanation = explain_task(task)

        st.markdown(explanation)

    if st.button("Generate Practice Questions"):
        with st.spinner("Creating practice questions..."):
            questions = generate_practice_questions(task)

        st.markdown(questions)

    if st.button("Mark Next Task as Completed"):
        mark_task_done(
            next_task_data["plan_index"],
            next_task_data["task_index"],
        )
        st.success("Task marked as completed.")
        st.rerun()


st.divider()

st.subheader("Saved Study Plans")

saved_plans = load_plans()

if not saved_plans:
    st.info("No saved plans yet.")
else:
    for plan_index, saved_plan in enumerate(saved_plans):
        with st.expander(
            f"Plan {plan_index + 1}: {saved_plan.get('goal', 'Untitled Goal')}"
        ):
            st.write("Days:", saved_plan.get("days"))
            st.write("Daily Time:", saved_plan.get("daily_time"))

            if st.button("Delete This Plan", key=f"delete_{plan_index}"):
                delete_plan(plan_index)
                st.success("Plan deleted.")
                st.rerun()

            tasks = saved_plan.get("tasks", [])

            for task_index, task in enumerate(tasks):
                st.markdown(f"### Day {task.get('day')}: {task.get('topic')}")
                st.write(f"**Task:** {task.get('task')}")
                st.write(f"**Practice:** {task.get('practice')}")
                st.write(f"**Output:** {task.get('output')}")
                st.write(f"**Status:** {task.get('status', 'pending')}")

                if task.get("status", "pending") != "completed":
                    if st.button(
                        "Mark this task as completed",
                        key=f"complete_{plan_index}_{task_index}",
                    ):
                        mark_task_done(plan_index, task_index)
                        st.success("Task marked as completed.")
                        st.rerun()

                st.divider()