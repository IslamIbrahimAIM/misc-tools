from datetime import UTC
from datetime import datetime
from datetime import time
from decimal import Decimal

from expenses.models import Expense
from expenses.repo.expense import ExpenseRepository


class ExpenseService:
    def __init__(self, repo: ExpenseRepository):
        self.repo = repo

    async def create_expense(
        self,
        title: str,
        description: str,
        amount: Decimal,
        category: str,
        created_at: str | None = None,
    ) -> Expense:
        title = title.strip()
        description = description.strip()
        category = category.strip()
        created_at_value = self._parse_datetime_input(created_at)

        if not title:
            raise ValueError("Expense title cannot be empty")

        if amount <= 0:
            raise ValueError("Amount must be greater than zero")

        if not category:
            raise ValueError("Category cannot be empty")

        return await self.repo.create_with_category(
            title=title,
            description=description,
            amount=amount,
            category_name=category,
            created_at=created_at_value,
        )

    async def list_expenses(
        self,
        created_from: str | None = None,
        created_to: str | None = None,
    ) -> list[Expense]:
        from_value = self._parse_datetime_input(created_from, range_end=False)
        to_value = self._parse_datetime_input(created_to, range_end=True)
        self._validate_date_range(from_value, to_value)
        return await self.repo.list_expenses(from_value, to_value)

    async def get_expense(self, title: str) -> Expense:
        title = self._normalize_required_text(title, "Expense title")
        expense = await self.repo.get_by_title(title)
        if expense is None:
            raise ValueError("Expense not found")
        return expense

    async def update_expense(
        self,
        current_title: str,
        *,
        title: str | None = None,
        description: str | None = None,
        amount: Decimal | None = None,
        category: str | None = None,
        created_at: str | None = None,
    ) -> Expense:
        expense = await self.get_expense(current_title)

        normalized_title = self._normalize_optional_text(title, "Expense title")
        normalized_description = self._normalize_optional_description(description)
        normalized_category = self._normalize_optional_text(category, "Category")
        created_at_value = self._parse_datetime_input(created_at)

        if amount is not None and amount <= 0:
            raise ValueError("Amount must be greater than zero")

        category_model = None
        if normalized_category is not None:
            category_model = await self.repo.get_or_create_category(normalized_category)

        return await self.repo.update(
            expense,
            title=normalized_title,
            description=normalized_description,
            amount=amount,
            category=category_model,
            created_at=created_at_value,
        )

    async def delete_expense(self, title: str) -> None:
        title = self._normalize_required_text(title, "Expense title")
        expenses = await self.repo.list_by_title(title)
        if not expenses:
            raise ValueError("Expense not found")
        for expense in expenses:
            await self.repo.delete(expense)

    async def search_expenses(
        self,
        query: str,
        created_from: str | None = None,
        created_to: str | None = None,
    ) -> list[Expense]:
        query = query.strip()
        if not query:
            raise ValueError("Search query cannot be empty")
        from_value = self._parse_datetime_input(created_from, range_end=False)
        to_value = self._parse_datetime_input(created_to, range_end=True)
        self._validate_date_range(from_value, to_value)
        return await self.repo.search(query, from_value, to_value)

    async def total_spend(
        self,
        created_from: str | None = None,
        created_to: str | None = None,
    ) -> Decimal:
        from_value = self._parse_datetime_input(created_from, range_end=False)
        to_value = self._parse_datetime_input(created_to, range_end=True)
        self._validate_date_range(from_value, to_value)
        return await self.repo.total_spend(from_value, to_value)

    async def category_spend(
        self,
        created_from: str | None = None,
        created_to: str | None = None,
    ) -> list[tuple[str, Decimal]]:
        from_value = self._parse_datetime_input(created_from, range_end=False)
        to_value = self._parse_datetime_input(created_to, range_end=True)
        self._validate_date_range(from_value, to_value)
        return await self.repo.grouped_spend_by_category(from_value, to_value)

    async def grouped_spend(
        self,
        bucket: str,
        by_category: bool = False,
        created_from: str | None = None,
        created_to: str | None = None,
    ) -> list[tuple[str, str | None, Decimal]]:
        bucket = bucket.strip().lower()
        if bucket not in {"day", "week", "month", "year"}:
            raise ValueError("Bucket must be one of: day, week, month, year")
        from_value = self._parse_datetime_input(created_from, range_end=False)
        to_value = self._parse_datetime_input(created_to, range_end=True)
        self._validate_date_range(from_value, to_value)
        return await self.repo.grouped_spend(
            bucket,
            by_category=by_category,
            created_from=from_value,
            created_to=to_value,
        )

    def _normalize_required_text(self, value: str, field_name: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError(f"{field_name} cannot be empty")
        return value

    def _normalize_optional_text(
        self,
        value: str | None,
        field_name: str,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()
        if not value:
            raise ValueError(f"{field_name} cannot be empty")
        return value

    def _normalize_optional_description(self, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip()

    def _parse_datetime_input(
        self,
        value: str | None,
        *,
        range_end: bool = False,
    ) -> datetime | None:
        if value is None:
            return None

        value = value.strip()
        if not value:
            raise ValueError("Date value cannot be empty")

        try:
            if "T" not in value and " " not in value:
                parsed_date = datetime.fromisoformat(value).date()
                parsed = datetime.combine(
                    parsed_date,
                    time.max if range_end else time.min,
                    tzinfo=UTC,
                )
            else:
                parsed = datetime.fromisoformat(value)
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=UTC)
                else:
                    parsed = parsed.astimezone(UTC)
        except ValueError as exc:
            raise ValueError(
                "Date must be ISO format like 2026-05-20 or 2026-05-20T14:30:00+04:00"
            ) from exc

        return parsed

    def _validate_date_range(
        self,
        created_from: datetime | None,
        created_to: datetime | None,
    ) -> None:
        if (
            created_from is not None
            and created_to is not None
            and created_from > created_to
        ):
            raise ValueError("From date cannot be after to date")
