import argparse

from rich.console import Console

from database import AsyncSessionLocal

from repo.task import TaskRepository
from services.task import TaskService
from ui.tables import build_tasks_table


console = Console()


async def run() -> None:
    parser = argparse.ArgumentParser( description="Async task manager CLI" )
    subparsers = parser.add_subparsers( dest="command", required=True, )
    add_parser = subparsers.add_parser( "add", help="Create a new task", )
    add_parser.add_argument( "title", help="Task title", )
    subparsers.add_parser( "list", help="List all tasks", )
    complete_parser = subparsers.add_parser( "complete", help="Complete a task", )
    complete_parser.add_argument( "title", help="Task title", )
    delete_parser = subparsers.add_parser( "delete", help="Delete a task", )
    delete_parser.add_argument( "title", help="Task title", )

    args = parser.parse_args()

    async with AsyncSessionLocal() as session:
        repo = TaskRepository(session)

        service = TaskService(repo)

        try:
            if args.command == "add":
                task = await service.create_task( args.title )
                console.print( f"[green]Created task:[/green] " f"{task.title}" )
            elif args.command == "list":
                tasks = await service.list_tasks()

                table = build_tasks_table(tasks)

                console.print(table)

            
            elif args.command == "complete":
                task = await service.complete_task( args.title )
                console.print( f"[green]Completed:[/green] " f"{task.title}" )
            elif args.command == "delete":
                await service.delete_task( args.title )
                console.print( f"[green]Deleted:[/green] " f"{args.title}" )
            await session.commit()

        except ValueError as exc:
            await session.rollback()

            console.print( f"[red]{exc}[/red]" )
        except Exception:
            await session.rollback()
            raise