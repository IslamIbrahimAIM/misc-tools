from rich.table import Table
from models.task import Task


def build_tasks_table(tasks: list[Task]) -> Table:
    table = Table(title="Tasks")
    table.add_column("ID", style="cyan")
    table.add_column("Title", style="white")
    table.add_column("Status", justify="center")
    table.add_column("Created-At", style="green")

    for task in tasks:
        status = task.status
        if status == "completed":
            status = "[green]completed[/green]"
        elif status == "pending":
            status = "[yellow]pending[/yellow]"

        table.add_row(
            str(task.id), task.title, status, task.created_at.strftime("%y-%m-%d %H:%M")
        )
    return table
