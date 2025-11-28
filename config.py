"""
配置管理模块
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """
    应用配置类
    """

    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://admin:password@localhost:5432/futures_quotes"

    # 文件监控配置
    MONITOR_DIR: str = "./monitor_dir"
    ENABLE_FILE_MONITOR: bool = True

    # API配置
    API_PORT: int = 8000
    API_HOST: str = "0.0.0.0"
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"

    # 解析器配置
    # 字节序：auto(自动检测), little(小端序), big(大端序)
    ENDIANNESS: str = "auto"

    # 应用设置
    APP_NAME: str = "Quote Parser"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    @property
    def cors_origins_list(self) -> List[str]:
        """将CORS origins字符串转换为列表"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(',')]

    @property
    def monitor_dir_absolute(self) -> str:
        """获取监控目录路径"""
        return os.path.abspath(self.MONITOR_DIR)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()

