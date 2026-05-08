import json
from pathlib import Path

DATA_FILE = Path("data/plans.json")


def load_plans():
    """
    Load all saved study plans from data/plans.json.
    If the file does not exist or has invalid JSON, return an empty list.
    """

    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return []


def save_all_plans(plans):
    """
    Save the full list of plans back to data/plans.json.
    """

    with open(DATA_FILE, "w") as file:
        json.dump(plans, file, indent=4)

    return True


def save_plan(plan):
    """
    Add one new study plan to the existing saved plans.
    """

    plans = load_plans()
    plans.append(plan)
    save_all_plans(plans)

    return True


def mark_task_done(plan_index, task_index):
    """
    Mark one specific task as completed.
    plan_index = which study plan
    task_index = which task inside that plan
    """

    plans = load_plans()

    if 0 <= plan_index < len(plans):
        tasks = plans[plan_index].get("tasks", [])

        if 0 <= task_index < len(tasks):
            tasks[task_index]["status"] = "completed"
            save_all_plans(plans)
            return True

    return False


def get_next_pending_task():
    """
    Find the first pending task from all saved study plans.
    This helps the app recommend what the user should study next.
    """

    plans = load_plans()

    for plan_index, plan in enumerate(plans):
        tasks = plan.get("tasks", [])

        for task_index, task in enumerate(tasks):
            if task.get("status", "pending") != "completed":
                return {
                    "plan_index": plan_index,
                    "task_index": task_index,
                    "goal": plan.get("goal", "Untitled Goal"),
                    "task": task,
                }

    return None


def get_progress_summary():
    """
    Calculate total tasks, completed tasks, pending tasks,
    and overall progress percentage.
    """

    plans = load_plans()

    total_tasks = 0
    completed_tasks = 0

    for plan in plans:
        tasks = plan.get("tasks", [])

        for task in tasks:
            total_tasks += 1

            if task.get("status", "pending") == "completed":
                completed_tasks += 1

    pending_tasks = total_tasks - completed_tasks

    if total_tasks == 0:
        progress_percentage = 0
    else:
        progress_percentage = round((completed_tasks / total_tasks) * 100, 2)

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "progress_percentage": progress_percentage,
    }


def delete_plan(plan_index):
    """
    Delete one saved study plan by its index.
    """

    plans = load_plans()

    if 0 <= plan_index < len(plans):
        plans.pop(plan_index)
        save_all_plans(plans)
        return True

    return False