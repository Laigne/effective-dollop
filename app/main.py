from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.api.routes import router
from app.db.session import Base, engine
from app.services.queue import JudgeQueue

queue = JudgeQueue()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    await queue.start()
    try:
        yield
    finally:
        await queue.shutdown()


app = FastAPI(title="Online Judge Test API", lifespan=lifespan)


async def get_queue() -> JudgeQueue:
    return queue


app.dependency_overrides[JudgeQueue] = get_queue
app.include_router(router)
