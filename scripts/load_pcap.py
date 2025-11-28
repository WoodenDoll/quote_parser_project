#!/usr/bin/env python3
"""
调试包解析的时候使用，测试阶段
手动加载PCAP文件并解析入库的脚本
python load_pcap.py /path/to/file.pcap
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from quote_parser.unpack_parser import PcapParser
from quote_parser.quote_parser import FuturesQuoteParser
from services.quote_business_server import QuoteService
from database.db import AsyncSessionLocal, init_db
from logs.logger import logger


async def load_pcap_file(file_path: str):
    """
    加载并解析PCAP文件
    """
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        logger.error(f"文件不存在: {file_path}")
        return False
    
    if not file_path_obj.is_file():
        logger.error(f"不是有效的文件: {file_path}")
        return False
    
    logger.info(f"开始处理PCAP文件: {file_path_obj.name}")
    
    try:
        # 验证文件
        if not PcapParser.validate_file(str(file_path_obj)):
            logger.error(f"无效的PCAP文件: {file_path_obj.name}")
            return False
        
        # 解析PCAP文件
        parser = PcapParser(str(file_path_obj))
        quotes_data = []
        package_count = 0
        valid_count = 0
        
        for packet in parser.parse():
            package_count += 1
            
            # 检查包数据长度 (168字节是期货行情包的固定长度)
            if len(packet.payload) == 168:
                try:
                    # 解析行情数据（自动检测字节序）
                    quote_data = FuturesQuoteParser.parse(
                        packet.payload,
                        packet.to_metadata()
                    )
                    quotes_data.append(quote_data)
                    valid_count += 1
                    
                    # 批量保存（每100条）
                    if len(quotes_data) >= 100:
                        await save_quotes(quotes_data)
                        quotes_data = []
                        logger.info(f"已保存 {valid_count} 条行情数据...")
                
                except Exception as e:
                    logger.error(f"解析行情数据失败 (包#{package_count}): {e}")
                    continue
        
        # 保存剩余数据
        if quotes_data:
            await save_quotes(quotes_data)
        
        logger.info(
            f"✅ PCAP文件解析完成: {file_path_obj.name}\n"
            f"   总包数量: {package_count}\n"
            f"   有效行情包: {valid_count}\n"
        )
        return True
        
    except Exception as e:
        logger.error(f"处理PCAP文件失败: {file_path_obj.name}, 错误: {e}")
        import traceback
        traceback.print_exc()
        return False


async def save_quotes(quotes_data: list):
    """
    批量保存行情数据到数据库
    """
    try:
        async with AsyncSessionLocal() as db:
            count = await QuoteService.bulk_create_quotes(db, quotes_data)
            await db.commit()
            logger.debug(f"批量保存 {count} 条行情数据到数据库")
    except Exception as e:
        logger.error(f"保存数据到数据库失败: {e}")
        raise


async def main():
    """主函数"""
    if len(sys.argv) < 2:
        sys.exit(1)
    
    pcap_file = sys.argv[1]
    
    # 初始化数据库
    logger.info("初始化数据库连接...")
    await init_db()
    
    # 处理文件
    success = await load_pcap_file(pcap_file)
    
    if success:
        print(f"\n✅ 成功！数据已入库")
        sys.exit(0)
    else:
        print(f"\n❌ 失败！请查看日志")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
