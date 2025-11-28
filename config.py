"""
配置管理模块
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """
    配置
    """
    DATABASE_URL: str = "postgresql+asyncpg://admin:password@localhost:5432/futures_quotes"

    # 文件监控
    MONITOR_DIR: str = "./monitor_dir"
    ENABLE_FILE_MONITOR: bool = True

    API_PORT: int = 8000
    API_HOST: str = "0.0.0.0"

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"

    # auto(自动检测), little(小端序), big(大端序)
    ENDIANNESS: str = "auto"

    APP_NAME: str = "Quote Parser"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    @property
    def monitor_dir_absolute(self) -> str:
        """获取监控目录路径"""
        return os.path.abspath(self.MONITOR_DIR)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()

