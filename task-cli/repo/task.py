from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.task import Task


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        title: str,
    ) -> Task:
        task = Task(title=title)

        self.session.add(task)

        await self.session.flush()
        await self.session.refresh(task)

        return task

    async def list(self) -> list[Task]:
        statement = select(Task)

        result = await self.session.execute(statement)

        return list(result.scalars().all())

    async def get_by_title(
        self,
        title: str,
    ) -> Task | None:
        statement = select(Task).where(
            Task.title == title
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def complete(
        self,
        task: Task,
    ) -> Task:
        task.status = "completed"

        await self.session.flush()
        await self.session.refresh(task)

        return task

    async def delete(
        self,
        task: Task,
    ) -> None:
        await self.session.delete(task)

        await self.session.flush()