import asyncio

from app.db.session import SessionLocal
from app.services.judge import judge_submission


class JudgeQueue:
    def __init__(self) -> None:
        self.queue: asyncio.Queue[int] = asyncio.Queue()
        self.worker_task: asyncio.Task | None = None

    async def start(self) -> None:
        if self.worker_task is None or self.worker_task.done():
            self.worker_task = asyncio.create_task(self._worker_loop())

    async def shutdown(self) -> None:
        if self.worker_task is not None:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass

    async def enqueue(self, submission_id: int) -> None:
        await self.queue.put(submission_id)

    async def _worker_loop(self) -> None:
        while True:
            submission_id = await self.queue.get()
            db = SessionLocal()
            try:
                judge_submission(db, submission_id)
            finally:
                db.close()
                self.queue.task_done()
