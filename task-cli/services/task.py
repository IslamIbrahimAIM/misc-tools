from models.task import Task
from repo.task import TaskRepository


class TaskService:
    def __init__( self, repo: TaskRepository, ):
        self.repo = repo

    async def create_task( self, title: str, ) -> Task:
        title = title.strip()

        if not title:
            raise ValueError("Task title cannot be empty")

        return await self.repo.create(title)

    async def list_tasks( self, ) -> list[Task]:
        return await self.repo.list()

    async def complete_task( self, title: str, ) -> Task:
        title = title.strip()

        task = await self.repo.get_by_title(title)

        if task is None:
            raise ValueError("Task not found")

        if task.status == "completed":
            raise ValueError("Task already completed")

        return await self.repo.complete(task)
    
    
    async def delete_task(self, title: str) -> None:
        task = await self.repo.get_by_title(title)
        if task is None:
            raise ValueError("Task not Found")
        await self.repo.delete(task)
