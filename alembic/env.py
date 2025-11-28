"""
Alembic环境配置
使用同步数据库迁移
"""
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# 导入配置和模型
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parents[1]))

from config import settings
from database.db import Base
from database.futures_quote_model import FuturesQuote  # 确保模型被导入

# Alembic Config对象
config = context.config

# 从环境变量设置数据库URL（使用同步驱动 psycopg2）
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace('+asyncpg', ''))

# 配置日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 目标元数据
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    离线模式运行迁移
    
    生成SQL脚本而不连接数据库
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    在线模式运行迁移
    
    连接到数据库并执行迁移
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


# 判断运行模式
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()