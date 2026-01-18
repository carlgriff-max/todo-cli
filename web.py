#!/usr/bin/env python3
"""Flask web UI for the todo app."""

import json
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
TODO_FILE = Path(__file__).parent / "todos.json"

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2, None: 3}


def load_todos():
    """Load todos from the JSON file."""
    if TODO_FILE.exists():
        return json.loads(TODO_FILE.read_text())
    return []


def save_todos(todos):
    """Save todos to the JSON file."""
    TODO_FILE.write_text(json.dumps(todos, indent=2))


def sort_todos(todos_with_index):
    """Sort todos by completion, priority, and due date."""
    def sort_key(item):
        _, todo = item
        done = 1 if todo["done"] else 0
        priority = PRIORITY_ORDER.get(todo.get("priority"), 3)
        due = todo.get("due") or "9999-99-99"
        return (done, priority, due)
    return sorted(todos_with_index, key=sort_key)


@app.route("/")
def index():
    """Display all todos."""
    todos = load_todos()
    todos_with_index = [(i, todo) for i, todo in enumerate(todos)]
    sorted_todos = sort_todos(todos_with_index)

    # Get unique tags for filter dropdown
    all_tags = set()
    for todo in todos:
        all_tags.update(todo.get("tags", []))

    today = datetime.now().strftime("%Y-%m-%d")

    return render_template("index.html",
                         todos=sorted_todos,
                         all_tags=sorted(all_tags),
                         today=today)


@app.route("/add", methods=["POST"])
def add():
    """Add a new todo."""
    task = request.form.get("task", "").strip()
    if not task:
        return redirect(url_for("index"))

    todo = {"task": task, "done": False}

    priority = request.form.get("priority")
    if priority in ["high", "medium", "low"]:
        todo["priority"] = priority

    due = request.form.get("due")
    if due:
        todo["due"] = due

    tags = request.form.get("tags", "").strip()
    if tags:
        todo["tags"] = [t.strip() for t in tags.split(",") if t.strip()]

    todos = load_todos()
    todos.append(todo)
    save_todos(todos)

    return redirect(url_for("index"))


@app.route("/toggle/<int:index>")
def toggle(index):
    """Toggle a todo's completion status."""
    todos = load_todos()
    if 0 <= index < len(todos):
        todos[index]["done"] = not todos[index]["done"]
        save_todos(todos)
    return redirect(url_for("index"))


@app.route("/delete/<int:index>")
def delete(index):
    """Delete a todo."""
    todos = load_todos()
    if 0 <= index < len(todos):
        todos.pop(index)
        save_todos(todos)
    return redirect(url_for("index"))


@app.route("/clear-completed")
def clear_completed():
    """Remove all completed todos."""
    todos = load_todos()
    todos = [t for t in todos if not t["done"]]
    save_todos(todos)
    return redirect(url_for("index"))


if __name__ == "__main__":
    print("\n✨ Todo app running at http://localhost:5001\n")
    app.run(debug=True, port=5001)
