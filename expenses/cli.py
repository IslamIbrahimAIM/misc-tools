import argparse
from decimal import Decimal
from decimal import InvalidOperation

from rich.console import Console

from expenses.database import AsyncSessionLocal
from expenses.repo.expense import ExpenseRepository
from expenses.services.expense import ExpenseService
from expenses.ui.tables import build_category_spend_table
from expenses.ui.tables import build_expenses_table
from expenses.ui.tables import build_spend_summary_table


console = Console()


async def run() -> None:
    parser = argparse.ArgumentParser(description="Async expenses CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Create new expense")
    add_parser.add_argument("title", help="Expense title")
    add_parser.add_argument("amount", help="Expense amount")
    add_parser.add_argument("category", help="Expense category")
    add_parser.add_argument(
        "--description",
        default="",
        help="Expense description",
    )
    add_parser.add_argument(
        "--date",
        help="Created date/time in ISO format",
    )

    list_parser = subparsers.add_parser("list", help="List all expenses")
    list_parser.add_argument("--from", dest="created_from", help="From date/time in ISO format")
    list_parser.add_argument("--to", dest="created_to", help="To date/time in ISO format")

    get_parser = subparsers.add_parser("get", help="Get expense by title")
    get_parser.add_argument("title", help="Expense title")

    update_parser = subparsers.add_parser("update", help="Update expense by title")
    update_parser.add_argument("title_lookup", help="Current expense title")
    update_parser.add_argument("--title", help="New expense title")
    update_parser.add_argument("--amount", help="New expense amount")
    update_parser.add_argument("--category", help="New expense category")
    update_parser.add_argument("--description", help="New expense description")
    update_parser.add_argument("--date", help="New created date/time in ISO format")

    delete_parser = subparsers.add_parser("delete", help="Delete expense by title")
    delete_parser.add_argument("title", help="Expense title")

    search_parser = subparsers.add_parser("search", help="Search expenses")
    search_parser.add_argument("query", help="Search text")
    search_parser.add_argument("--from", dest="created_from", help="From date/time in ISO format")
    search_parser.add_argument("--to", dest="created_to", help="To date/time in ISO format")

    summary_parser = subparsers.add_parser("summary", help="Show spending summary")
    summary_parser.add_argument(
        "--bucket",
        choices=["day", "week", "month", "year"],
        help="Group spend by time bucket",
    )
    summary_parser.add_argument(
        "--by-category",
        action="store_true",
        help="Group spend by category too",
    )
    summary_parser.add_argument("--from", dest="created_from", help="From date/time in ISO format")
    summary_parser.add_argument("--to", dest="created_to", help="To date/time in ISO format")

    args = parser.parse_args()

    async with AsyncSessionLocal() as session:
        repo = ExpenseRepository(session)
        service = ExpenseService(repo)

        try:
            if args.command == "add":
                try:
                    amount = Decimal(args.amount)
                except InvalidOperation as exc:
                    raise ValueError("Amount must be valid number") from exc

                expense = await service.create_expense(
                    title=args.title,
                    description=args.description,
                    amount=amount,
                    category=args.category,
                    created_at=args.date,
                )
                console.print(
                    f"[green]Created expense:[/green] {expense.title} "
                    f"({expense.amount} / {expense.category.name})"
                )
            elif args.command == "list":
                expenses = await service.list_expenses(
                    created_from=args.created_from,
                    created_to=args.created_to,
                )
                console.print(build_expenses_table(expenses))
            elif args.command == "get":
                expense = await service.get_expense(args.title)
                console.print(build_expenses_table([expense]))
            elif args.command == "update":
                amount = None
                if args.amount is not None:
                    try:
                        amount = Decimal(args.amount)
                    except InvalidOperation as exc:
                        raise ValueError("Amount must be valid number") from exc

                if (
                    args.title is None
                    and amount is None
                    and args.category is None
                    and args.description is None
                    and args.date is None
                ):
                    raise ValueError("Provide at least one field to update")

                expense = await service.update_expense(
                    args.title_lookup,
                    title=args.title,
                    description=args.description,
                    amount=amount,
                    category=args.category,
                    created_at=args.date,
                )
                console.print(
                    f"[green]Updated expense:[/green] {expense.title} "
                    f"({expense.amount} / {expense.category.name})"
                )
            elif args.command == "delete":
                await service.delete_expense(args.title)
                console.print(f"[green]Deleted expense(s):[/green] {args.title}")
            elif args.command == "search":
                expenses = await service.search_expenses(
                    args.query,
                    created_from=args.created_from,
                    created_to=args.created_to,
                )
                console.print(build_expenses_table(expenses))
            elif args.command == "summary":
                if args.bucket is None and args.by_category:
                    rows = await service.category_spend(
                        created_from=args.created_from,
                        created_to=args.created_to,
                    )
                    console.print(build_category_spend_table(rows))
                elif args.bucket is None:
                    total = await service.total_spend(
                        created_from=args.created_from,
                        created_to=args.created_to,
                    )
                    console.print(f"[green]Total spend:[/green] {total:.2f}")
                else:
                    rows = await service.grouped_spend(
                        args.bucket,
                        by_category=args.by_category,
                        created_from=args.created_from,
                        created_to=args.created_to,
                    )
                    console.print(
                        build_spend_summary_table(
                            rows,
                            by_category=args.by_category,
                        )
                    )

            await session.commit()
        except ValueError as exc:
            await session.rollback()
            console.print(f"[red]{exc}[/red]")
        except Exception:
            await session.rollback()
            raise
