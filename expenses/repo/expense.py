from datetime import datetime
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy import or_
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from expenses.models import Category
from expenses.models import Expense


class ExpenseRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_category_by_name(self, category: str) -> Category | None:
        statement = select(Category).where(Category.name == category)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create_category(self, name: str) -> Category:
        category = Category(name=name)
        self.session.add(category)
        await self.session.flush()
        await self.session.refresh(category)
        return category

    async def create(
        self,
        title: str,
        description: str,
        amount: Decimal,
        category: Category,
        created_at: datetime | None = None,
    ) -> Expense:
        expense = Expense(
            title=title,
            description=description,
            amount=amount,
            category=category,
        )
        if created_at is not None:
            expense.created_at = created_at
        self.session.add(expense)
        await self.session.flush()
        return expense

    async def list_expenses(
        self,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[Expense]:
        statement = select(Expense).options(selectinload(Expense.category))
        statement = self._apply_date_filters(statement, created_from, created_to)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def get_by_title(self, title: str) -> Expense | None:
        expenses = await self.list_by_title(title)
        if not expenses:
            return None
        if len(expenses) > 1:
            raise ValueError("Multiple expenses found with same title")
        return expenses[0]

    async def list_by_title(self, title: str) -> list[Expense]:
        statement = (
            select(Expense)
            .options(selectinload(Expense.category))
            .where(func.lower(Expense.title) == title.lower())
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def update(
        self,
        expense: Expense,
        *,
        title: str | None = None,
        description: str | None = None,
        amount: Decimal | None = None,
        category: Category | None = None,
        created_at: datetime | None = None,
    ) -> Expense:
        if title is not None:
            expense.title = title
        if description is not None:
            expense.description = description
        if amount is not None:
            expense.amount = amount
        if category is not None:
            expense.category = category
        if created_at is not None:
            expense.created_at = created_at

        await self.session.flush()
        return expense

    async def delete(self, expense: Expense) -> None:
        await self.session.delete(expense)
        await self.session.flush()

    async def search(
        self,
        query: str,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[Expense]:
        pattern = f"%{query}%"
        statement = (
            select(Expense)
            .join(Expense.category)
            .options(selectinload(Expense.category))
            .where(
                or_(
                    Expense.title.ilike(pattern),
                    Expense.description.ilike(pattern),
                    Category.name.ilike(pattern),
                )
            )
        )
        statement = self._apply_date_filters(statement, created_from, created_to)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def create_with_category(
        self,
        title: str,
        description: str,
        amount: Decimal,
        category_name: str,
        created_at: datetime | None = None,
    ) -> Expense:
        category = await self.get_category_by_name(category_name)
        if category is None:
            category = await self.create_category(category_name)

        return await self.create(
            title,
            description,
            amount,
            category,
            created_at=created_at,
        )

    async def get_or_create_category(self, category_name: str) -> Category:
        category = await self.get_category_by_name(category_name)
        if category is None:
            category = await self.create_category(category_name)
        return category

    async def total_spend(
        self,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> Decimal:
        statement = select(func.coalesce(func.sum(Expense.amount), 0))
        statement = self._apply_date_filters(statement, created_from, created_to)
        result = await self.session.execute(statement)
        return result.scalar_one()

    async def grouped_spend(
        self,
        bucket: str,
        by_category: bool = False,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[tuple[str, str | None, Decimal]]:
        bucket_expr = self._bucket_expression(bucket)
        if by_category:
            statement = (
                select(
                    bucket_expr.label("bucket"),
                    Category.name.label("category"),
                    func.coalesce(func.sum(Expense.amount), 0).label("total"),
                )
                .join(Expense.category)
                .group_by(bucket_expr, Category.name)
                .order_by(bucket_expr, Category.name)
            )
        else:
            statement = (
                select(
                    bucket_expr.label("bucket"),
                    func.coalesce(func.sum(Expense.amount), 0).label("total"),
                )
                .group_by(bucket_expr)
                .order_by(bucket_expr)
            )
        statement = self._apply_date_filters(statement, created_from, created_to)
        result = await self.session.execute(statement)
        if by_category:
            return list(result.all())
        return [(bucket, None, total) for bucket, total in result.all()]

    async def grouped_spend_by_category(
        self,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[tuple[str, Decimal]]:
        statement = (
            select(
                Category.name.label("category"),
                func.coalesce(func.sum(Expense.amount), 0).label("total"),
            )
            .join(Expense.category)
            .group_by(Category.name)
            .order_by(Category.name)
        )
        statement = self._apply_date_filters(statement, created_from, created_to)
        result = await self.session.execute(statement)
        return list(result.all())

    def _bucket_expression(self, bucket: str):
        bucket_formats = {
            "day": "%Y-%m-%d",
            "week": "%Y-W%W",
            "month": "%Y-%m",
            "year": "%Y",
        }
        if bucket not in bucket_formats:
            raise ValueError("Unsupported bucket")
        return func.strftime(bucket_formats[bucket], Expense.created_at)

    def _apply_date_filters(self, statement, created_from, created_to):
        if created_from is not None:
            statement = statement.where(Expense.created_at >= created_from)
        if created_to is not None:
            statement = statement.where(Expense.created_at <= created_to)
        return statement
