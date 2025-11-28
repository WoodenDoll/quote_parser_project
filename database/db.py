"""
数据库连接模块
使用SQLAlchemy 2.0异步引擎和asyncpg驱动

选择理由：
1. SQLAlchemy 2.0  ORM，支持异步
2. asyncpg - PostgreSQL异步驱动
3. 连接池管理 - 提高并发性能
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator

from config import settings
from logs.logger import logger

# 创建异步数据库引擎
# echo=settings.DEBUG 在调试模式下输出SQL语句
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    pool_pre_ping=True,
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
)

# 创建异步会话
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# 创建基类
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话（依赖注入）
    FastAPI依赖注入函数，自动管理数据库会话的生命周期
    AsyncSession: 数据库会话
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"数据库会话错误: {e}")
            raise
        finally:
            await session.close()


async def init_db():
    """
    初始化数据库
    创建所有表（开发环境使用，生产环境使用Alembic迁移）
    """
    async with engine.begin() as conn:
        # 在开发环境中可以使用，生产环境应该使用Alembic
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库初始化完成")


async def close_db():
    """
    关闭数据库连接
    """
    await engine.dispose()
    logger.info("数据库连接已关闭")

