#!/usr/bin/env python3
"""A simple CLI todo app with priorities, due dates, tags, and search."""

import json
import sys
from datetime import datetime
from pathlib import Path

TODO_FILE = Path(__file__).parent / "todos.json"

PRIORITY_SYMBOLS = {"high": "!!!", "medium": "!!", "low": "!"}
PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2, None: 3}


def load_todos():
    """Load todos from the JSON file."""
    if TODO_FILE.exists():
        return json.loads(TODO_FILE.read_text())
    return []


def save_todos(todos):
    """Save todos to the JSON file."""
    TODO_FILE.write_text(json.dumps(todos, indent=2))


def format_todo(index, todo):
    """Format a single todo for display."""
    status = "✓" if todo["done"] else " "

    # Priority indicator
    priority = todo.get("priority")
    priority_str = f" {PRIORITY_SYMBOLS[priority]}" if priority else ""

    # Due date
    due = todo.get("due")
    due_str = ""
    if due:
        due_date = datetime.strptime(due, "%Y-%m-%d").date()
        today = datetime.now().date()
        if todo["done"]:
            due_str = f" (due: {due})"
        elif due_date < today:
            due_str = f" (OVERDUE: {due})"
        elif due_date == today:
            due_str = f" (due: TODAY)"
        else:
            due_str = f" (due: {due})"

    # Tags
    tags = todo.get("tags", [])
    tags_str = f" [{', '.join(tags)}]" if tags else ""

    return f"  {index}. [{status}]{priority_str} {todo['task']}{due_str}{tags_str}"


def list_todos(filter_tag=None):
    """Display all todos, optionally filtered by tag."""
    todos = load_todos()

    if filter_tag:
        todos = [t for t in todos if filter_tag.lower() in [tag.lower() for tag in t.get("tags", [])]]

    if not todos:
        if filter_tag:
            print(f"No todos with tag '{filter_tag}'")
        else:
            print("No todos yet! Add one with: python todo.py add 'your task'")
        return

    # Sort: incomplete first, then by priority, then by due date
    def sort_key(t):
        done = 1 if t["done"] else 0
        priority = PRIORITY_ORDER.get(t.get("priority"), 3)
        due = t.get("due") or "9999-99-99"
        return (done, priority, due)

    todos_with_index = [(i + 1, t) for i, t in enumerate(load_todos())]
    if filter_tag:
        todos_with_index = [(i, t) for i, t in todos_with_index
                           if filter_tag.lower() in [tag.lower() for tag in t.get("tags", [])]]

    sorted_todos = sorted(todos_with_index, key=lambda x: sort_key(x[1]))

    print("\nYour todos:")
    print("-" * 50)
    for idx, todo in sorted_todos:
        print(format_todo(idx, todo))
    print()


def add_todo(task, priority=None, due=None, tags=None):
    """Add a new todo with optional priority, due date, and tags."""
    todos = load_todos()

    todo = {"task": task, "done": False}

    if priority and priority.lower() in PRIORITY_SYMBOLS:
        todo["priority"] = priority.lower()

    if due:
        try:
            datetime.strptime(due, "%Y-%m-%d")
            todo["due"] = due
        except ValueError:
            print(f"Invalid date format '{due}'. Use YYYY-MM-DD.")
            return

    if tags:
        todo["tags"] = [t.strip() for t in tags.split(",")]

    todos.append(todo)
    save_todos(todos)
    print(f"Added: {task}")
    if priority:
        print(f"  Priority: {priority}")
    if due:
        print(f"  Due: {due}")
    if tags:
        print(f"  Tags: {tags}")


def complete_todo(index):
    """Mark a todo as complete."""
    todos = load_todos()
    if 1 <= index <= len(todos):
        todos[index - 1]["done"] = True
        save_todos(todos)
        print(f"Completed: {todos[index - 1]['task']}")
    else:
        print(f"Invalid todo number. You have {len(todos)} todos.")


def remove_todo(index):
    """Remove a todo."""
    todos = load_todos()
    if 1 <= index <= len(todos):
        removed = todos.pop(index - 1)
        save_todos(todos)
        print(f"Removed: {removed['task']}")
    else:
        print(f"Invalid todo number. You have {len(todos)} todos.")


def search_todos(query):
    """Search todos by keyword."""
    todos = load_todos()
    query_lower = query.lower()

    matches = []
    for i, todo in enumerate(todos, 1):
        if query_lower in todo["task"].lower():
            matches.append((i, todo))
        elif any(query_lower in tag.lower() for tag in todo.get("tags", [])):
            matches.append((i, todo))

    if not matches:
        print(f"No todos matching '{query}'")
        return

    print(f"\nSearch results for '{query}':")
    print("-" * 50)
    for idx, todo in matches:
        print(format_todo(idx, todo))
    print()


def print_help():
    """Show usage instructions."""
    print("""
Todo CLI - A simple task manager

Usage:
  python todo.py                        Show all todos
  python todo.py list                   Show all todos (sorted by priority/due date)
  python todo.py list -t <tag>          Show todos with a specific tag
  python todo.py add "task"             Add a new todo
  python todo.py add "task" -p high     Add with priority (high/medium/low)
  python todo.py add "task" -d 2025-12-31   Add with due date
  python todo.py add "task" -t work,urgent  Add with tags
  python todo.py done <number>          Mark a todo as complete
  python todo.py remove <number>        Remove a todo
  python todo.py search <query>         Search todos by keyword or tag
  python todo.py help                   Show this help message

Examples:
  python todo.py add "Finish report" -p high -d 2025-01-20 -t work
  python todo.py list -t work
  python todo.py search report
""")


def parse_args(args):
    """Parse command line arguments for flags."""
    result = {"args": [], "priority": None, "due": None, "tags": None}
    i = 0
    while i < len(args):
        if args[i] == "-p" and i + 1 < len(args):
            result["priority"] = args[i + 1]
            i += 2
        elif args[i] == "-d" and i + 1 < len(args):
            result["due"] = args[i + 1]
            i += 2
        elif args[i] == "-t" and i + 1 < len(args):
            result["tags"] = args[i + 1]
            i += 2
        else:
            result["args"].append(args[i])
            i += 1
    return result


def main():
    if len(sys.argv) < 2:
        list_todos()
        return

    command = sys.argv[1].lower()

    if command == "list":
        parsed = parse_args(sys.argv[2:])
        list_todos(filter_tag=parsed["tags"])
    elif command == "add" and len(sys.argv) >= 3:
        parsed = parse_args(sys.argv[2:])
        task = " ".join(parsed["args"])
        add_todo(task, priority=parsed["priority"], due=parsed["due"], tags=parsed["tags"])
    elif command == "done" and len(sys.argv) >= 3:
        complete_todo(int(sys.argv[2]))
    elif command == "remove" and len(sys.argv) >= 3:
        remove_todo(int(sys.argv[2]))
    elif command == "search" and len(sys.argv) >= 3:
        search_todos(" ".join(sys.argv[2:]))
    elif command == "help":
        print_help()
    else:
        print_help()


if __name__ == "__main__":
    main()
