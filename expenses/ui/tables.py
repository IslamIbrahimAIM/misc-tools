from rich.table import Table

from expenses.models import Expense


def build_expenses_table(expenses: list[Expense]) -> Table:
    table = Table(title="Expenses")
    table.add_column("ID", style="cyan")
    table.add_column("Title", style="white")
    table.add_column("Amount", justify="right", style="green")
    table.add_column("Category", style="yellow")
    table.add_column("Description", style="white")
    table.add_column("Created-At", style="magenta")

    for expense in expenses:
        table.add_row(
            str(expense.id),
            expense.title,
            f"{expense.amount:.2f}",
            expense.category.name,
            expense.description,
            expense.created_at.strftime("%y-%m-%d %H:%M"),
        )

    return table


def build_spend_summary_table(
    rows: list[tuple[str, str | None, object]],
    by_category: bool = False,
) -> Table:
    table = Table(title="Spend Summary")
    table.add_column("Bucket", style="cyan")
    if by_category:
        table.add_column("Category", style="yellow")
    table.add_column("Total", justify="right", style="green")

    for bucket, category, total in rows:
        if by_category:
            table.add_row(bucket, category or "-", f"{total:.2f}")
        else:
            table.add_row(bucket, f"{total:.2f}")

    return table


def build_category_spend_table(rows: list[tuple[str, object]]) -> Table:
    table = Table(title="Category Spend")
    table.add_column("Category", style="yellow")
    table.add_column("Total", justify="right", style="green")

    for category, total in rows:
        table.add_row(category, f"{total:.2f}")

    return table
