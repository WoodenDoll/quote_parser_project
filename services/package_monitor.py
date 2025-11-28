"""
文件监控服务
"""
import asyncio
import time
from pathlib import Path
from typing import Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from quote_parser.unpack_parser import PcapParser
from quote_parser.quote_parser import FuturesQuoteParser
from services.quote_business_server import QuoteService
from database.db import AsyncSessionLocal
from logs.logger import logger
from config import settings
import threading


class PcapFileHandler(FileSystemEventHandler):
    """
    监控并且解析解析pcap文件
    """
    def __init__(self, monitor_dir: str):
        """
        初始化
        """
        super().__init__()
        self.monitor_dir = Path(monitor_dir)
        self._processing_files = set() 
        logger.info(f"文件监控器已初始化，监控目录: {self.monitor_dir}")

    def on_created(self, event):
        """
        监控目录中，有新数据包产生后，文件创建事件回调
        """
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        # 只处理PCAP文件
        if file_path.suffix.lower() not in ['.pcap']:
            logger.debug(f"忽略非PCAP文件: {file_path.name}")
            return

        # 文件如果正在处理，跳过，不再处理
        if str(file_path) in self._processing_files:
            logger.debug(f"文件正在处理中，跳过: {file_path.name}")
            return
        logger.info(f"检测到新PCAP文件: {file_path.name}")
        thread = threading.Thread(target=self._process_file_sync, args=(file_path,))
        thread.daemon = True
        thread.start()

    def _process_file_sync(self, file_path: Path):
        """
        同步处理PCAP文件
        """
        self._processing_files.add(str(file_path))

        try:
            # 强制等待，是为了避免读取正在写入的文件
            time.sleep(1)
            if not PcapParser.validate_file(str(file_path)):
                logger.warning(f"无效的PCAP文件: {file_path.name}")
                return
            logger.info(f"开始解析PCAP文件: {file_path.name}")
            parser = PcapParser(str(file_path))
            quotes_data = []
            package_count = 0
            valid_count = 0

            for packet in parser.parse():
                package_count += 1
                if len(packet.payload) == 168:
                    try:
                        quote_data = FuturesQuoteParser.parse(
                            packet.payload,
                            packet.to_metadata()
                        )
                        quotes_data.append(quote_data)
                        valid_count += 1
                        # 批量保存（每100条）
                        if len(quotes_data) >= 100:
                            self._save_quotes_sync(quotes_data)
                            quotes_data = []

                    except Exception as e:
                        logger.error(f"解析行情数据失败 (包#{package_count}): {e}")
                        continue

            # 保存剩余数据
            if quotes_data:
                self._save_quotes_sync(quotes_data)

            logger.info(
                f"PCAP文件解析完成: {file_path.name}, "
                f"总数量={package_count}, 有效行情包数量={valid_count}"
            )
        except Exception as e:
            logger.error(f"处理PCAP文件失败: {file_path.name}, 错误: {e}")

        finally:
            self._processing_files.discard(str(file_path))

    def _save_quotes_sync(self, quotes_data: list):
        """
        批量保存行情数据到数据库
        """
        try:
            # 创建新的事件循环并运行异步函数
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(self._save_quotes_async(quotes_data))
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"保存数据到数据库失败: {e}")
    
    async def _save_quotes_async(self, quotes_data: list):
        """
        保存行情数据
        """
        async with AsyncSessionLocal() as db:
            count = await QuoteService.bulk_create_quotes(db, quotes_data)
            await db.commit()
            logger.info(f"批量保存 {count} 条行情数据到数据库")


class PcapFileMonitor:
    """
    PCAP文件监控服务
    """

    def __init__(self, monitor_dir: Optional[str] = None):
        """
        初始化
        """
        self.monitor_dir = monitor_dir or settings.monitor_dir_absolute
        self.observer: Optional[Observer] = None
        self.event_handler: Optional[PcapFileHandler] = None

        # 验证监控目录是否存在
        Path(self.monitor_dir).mkdir(parents=True, exist_ok=True)

        logger.info(f"文件监控服务已初始化: {self.monitor_dir}")

    def start(self):
        """
        启动监控服务
        """
        if self.observer is not None:
            logger.warning("监控服务已在运行")
            return

        self.event_handler = PcapFileHandler(self.monitor_dir)
        self.observer = Observer()
        self.observer.schedule(
            self.event_handler,
            self.monitor_dir,
            recursive=False 
        )
        self.observer.start()
        logger.info(f"✅ 文件监控服务已启动，监控目录: {self.monitor_dir}")

    def stop(self):
        """
        停止监控服务
        """
        if self.observer is None:
            logger.warning("监控服务未运行")
            return
        self.observer.stop()
        self.observer.join()
        self.observer = None
        logger.info("文件监控服务已停止")

    def is_running(self) -> bool:
        """
        检查监控服务是否正在运行
        """
        return self.observer is not None and self.observer.is_alive()


file_monitor: Optional[PcapFileMonitor] = None


def get_file_monitor() -> PcapFileMonitor:
    """
    文件监控器对象
    """
    global file_monitor
    if file_monitor is None:
        file_monitor = PcapFileMonitor()
    return file_monitor


def start_file_monitor():
    """启动文件监控服务"""
    if settings.ENABLE_FILE_MONITOR:
        monitor = get_file_monitor()
        monitor.start()
        logger.info("文件监控服务已启动！！！")
    else:
        logger.info("文件监控服务已禁用（配置文件中ENABLE_FILE_MONITOR为false）")


def stop_file_monitor():
    """停止文件监控服务"""
    global file_monitor
    if file_monitor is not None:
        file_monitor.stop()
        file_monitor = None

