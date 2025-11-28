"""
web应用主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path

from config import settings
from database.db import init_db, close_db
from api.routes import router
from logs.logger import setup_logger
from services.package_monitor import start_file_monitor, stop_file_monitor
import uvicorn

logger = setup_logger("uvicorn", settings.LOG_LEVEL, settings.LOG_FILE)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动
    logger.info(f"启动 {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    logger.info("数据库初始化完成")

    # 启动文件监控服务
    start_file_monitor()

    yield
    # 关闭监控服务
    stop_file_monitor()
    await close_db()
    logger.info("应用已关闭！！！")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="期货行情PCAP数据包解析系统",
    lifespan=lifespan
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 设置路由
app.include_router(router)

# 挂载静态文件（Web界面）
web_dir = Path(__file__).parent / "web"
if web_dir.exists():
    app.mount("/web", StaticFiles(directory=str(web_dir), html=True), name="web")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "api": "/api",
        "web": "/web/index.html"
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )

