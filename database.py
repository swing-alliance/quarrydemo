from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Date, Integer, String, Boolean, Text  # 建议导入 Text 处理长文本
from datetime import date

DATABASE_URL = "sqlite+aiosqlite:///./inspections.db"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class Inspection(Base):
    __tablename__ = "inspections"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    inspection_date: Mapped[date] = mapped_column(Date)
    team_id: Mapped[int] = mapped_column(Integer)
    area_id: Mapped[int] = mapped_column(Integer)
    shift: Mapped[str] = mapped_column(String)
    photo_path: Mapped[str] = mapped_column(String)
    
    # 状态字段
    is_safe: Mapped[bool] = mapped_column(Boolean, nullable=True, default=None)
    
    # --- 关键新增：存放 AI 的详细分析报告 ---
    ai_result: Mapped[str] = mapped_column(Text, nullable=True) 

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)