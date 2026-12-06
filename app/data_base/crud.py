from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.data_base.models import Base, TaskRecord

DATABASE_URL = "sqlite+aiosqlite:///bot_database.db"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    """Creates a database file and all described tables when the program starts."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def save_task_record(telegram_id: int, image_path: str, ai_answer: str) -> TaskRecord:
    """Saves a new record of the solved task to the database."""
    async with async_session() as session:
        record = TaskRecord(
            telegram_id=telegram_id,
            image_path=image_path,
            ai_answer=ai_answer,
        )
        session.add(record)
        await session.commit()
        await session.refresh(record)
        return record


async def get_user_history(telegram_id: int, limit: int = 5) -> list[TaskRecord]:
    """Возвращает последние решённые задачи конкретного пользователя."""
    async with async_session() as session:
        query = (
            select(TaskRecord)
            .where(TaskRecord.telegram_id == telegram_id)
            .order_by(TaskRecord.id.desc())
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all())
