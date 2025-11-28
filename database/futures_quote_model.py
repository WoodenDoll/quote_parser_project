"""
定义futures_quotes表结构
"""

from sqlalchemy import Column, BigInteger, String, Integer, SmallInteger, Float, TIMESTAMP, LargeBinary, Text, Index, \
    CHAR
from sqlalchemy.sql import func
from datetime import datetime

from database.db import Base


class FuturesQuote(Base):
    """
    期货Level2行情数据表模型
    """
    __tablename__ = "futures_quotes"

    # 主键
    id = Column(BigInteger, primary_key=True, index=True, comment="主键ID")

    # PCAP包元数据
    capture_timestamp = Column(
        TIMESTAMP,
        nullable=False,
        index=True,
        comment="PCAP包捕获时间戳（微秒精度）"
    )
    source_ip = Column(String(45), comment="源IP地址（支持IPv6）")
    source_port = Column(Integer, comment="源端口")
    dest_ip = Column(String(45), comment="目标IP地址")
    dest_port = Column(Integer, comment="目标端口")

    # 行情数据字段（对应168字节结构）
    sequence = Column(Integer, nullable=False, comment="序号")
    exchange_id = Column(
        CHAR(1),
        nullable=False,
        index=True,
        comment="市场标识：1=上期所, 2=金属指数, 7=能源"
    )
    channel_id = Column(SmallInteger, nullable=False, comment="通道号")
    symbol = Column(String(8), nullable=False, index=True, comment="合约名称")

    # 更新时间字段（原始值，不做转换）
    update_time_h = Column(SmallInteger, nullable=False, comment="更新时间-时")
    update_time_m = Column(SmallInteger, nullable=False, comment="更新时间-分")
    update_time_s = Column(SmallInteger, nullable=False, comment="更新时间-秒")
    snap_millisec = Column(SmallInteger, nullable=False, comment="毫秒")

    # 价格和成交信息
    last_px = Column(Float(precision=53), comment="最新价")
    volume = Column(Integer, comment="成交量")
    turnover = Column(Float(precision=53), comment="成交额")
    open_interest = Column(Float(precision=53), comment="持仓量")

    # 买盘五档
    bid1_px = Column(Float(precision=53), comment="买一价")
    bid1_share = Column(Integer, comment="买一量")
    bid2_px = Column(Float(precision=53), comment="买二价")
    bid2_share = Column(Integer, comment="买二量")
    bid3_px = Column(Float(precision=53), comment="买三价")
    bid3_share = Column(Integer, comment="买三量")
    bid4_px = Column(Float(precision=53), comment="买四价")
    bid4_share = Column(Integer, comment="买四量")
    bid5_px = Column(Float(precision=53), comment="买五价")
    bid5_share = Column(Integer, comment="买五量")

    # 卖盘五档
    ask1_px = Column(Float(precision=53), comment="卖一价")
    ask1_share = Column(Integer, comment="卖一量")
    ask2_px = Column(Float(precision=53), comment="卖二价")
    ask2_share = Column(Integer, comment="卖二量")
    ask3_px = Column(Float(precision=53), comment="卖三价")
    ask3_share = Column(Integer, comment="卖三量")
    ask4_px = Column(Float(precision=53), comment="卖四价")
    ask4_share = Column(Integer, comment="卖四量")
    ask5_px = Column(Float(precision=53), comment="卖五价")
    ask5_share = Column(Integer, comment="卖五量")

    reserve = Column(LargeBinary(1), comment="保留字段")

    # 元数据字段
    source_file = Column(String(255), comment="来源PCAP文件名")
    endianness = Column(
        CHAR(1),
        default='<',
        comment="数据字节序：< 小端序, > 大端序"
    )
    created_at = Column(
        TIMESTAMP,
        server_default=func.now(),
        comment="记录创建时间"
    )

    # 复合索引
    __table_args__ = (
        Index('idx_symbol_capture_time', 'symbol', 'capture_timestamp'),
        Index('idx_exchange_symbol', 'exchange_id', 'symbol'),
        {'comment': '期货Level2行情数据表'}
    )

    def __repr__(self):
        return (f"<FuturesQuote(id={self.id}, symbol={self.symbol}, "
                f"last_px={self.last_px}, capture_time={self.capture_timestamp})>")

