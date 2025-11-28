"""
行情数据Pydantic模式
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class FuturesQuoteBase(BaseModel):
    """行情数据基础模式"""
    sequence: int = Field(..., description="序号")
    exchange_id: str = Field(..., max_length=1, description="市场标识")
    channel_id: int = Field(..., description="通道号")
    symbol: str = Field(..., max_length=8, description="合约名称")
    
    update_time_h: int = Field(..., ge=0, le=23, description="更新时间-时")
    update_time_m: int = Field(..., ge=0, le=59, description="更新时间-分")
    update_time_s: int = Field(..., ge=0, le=59, description="更新时间-秒")
    snap_millisec: int = Field(..., ge=0, description="毫秒")
    
    last_px: Optional[float] = Field(None, description="最新价")
    volume: Optional[int] = Field(None, description="成交量")
    turnover: Optional[float] = Field(None, description="成交额")
    open_interest: Optional[float] = Field(None, description="持仓量")


class FuturesQuoteCreate(FuturesQuoteBase):
    """创建行情数据的模式"""
    capture_timestamp: datetime = Field(..., description="捕获时间戳")
    source_ip: Optional[str] = Field(None, description="源IP")
    source_port: Optional[int] = Field(None, description="源端口")
    dest_ip: Optional[str] = Field(None, description="目标IP")
    dest_port: Optional[int] = Field(None, description="目标端口")
    
    # 买卖五档
    bid1_px: Optional[float] = None
    bid1_share: Optional[int] = None
    bid2_px: Optional[float] = None
    bid2_share: Optional[int] = None
    bid3_px: Optional[float] = None
    bid3_share: Optional[int] = None
    bid4_px: Optional[float] = None
    bid4_share: Optional[int] = None
    bid5_px: Optional[float] = None
    bid5_share: Optional[int] = None
    
    ask1_px: Optional[float] = None
    ask1_share: Optional[int] = None
    ask2_px: Optional[float] = None
    ask2_share: Optional[int] = None
    ask3_px: Optional[float] = None
    ask3_share: Optional[int] = None
    ask4_px: Optional[float] = None
    ask4_share: Optional[int] = None
    ask5_px: Optional[float] = None
    ask5_share: Optional[int] = None
    
    reserve: Optional[bytes] = None
    source_file: Optional[str] = None
    endianness: str = Field(default='<', description="字节序")


class FuturesQuoteResponse(FuturesQuoteBase):
    """查询返回的行情数据模式"""
    id: int
    capture_timestamp: datetime
    source_ip: Optional[str] = None
    source_port: Optional[int] = None
    dest_ip: Optional[str] = None
    dest_port: Optional[int] = None
    
    # 买卖五档
    bid1_px: Optional[float] = None
    bid1_share: Optional[int] = None
    bid2_px: Optional[float] = None
    bid2_share: Optional[int] = None
    bid3_px: Optional[float] = None
    bid3_share: Optional[int] = None
    bid4_px: Optional[float] = None
    bid4_share: Optional[int] = None
    bid5_px: Optional[float] = None
    bid5_share: Optional[int] = None
    
    ask1_px: Optional[float] = None
    ask1_share: Optional[int] = None
    ask2_px: Optional[float] = None
    ask2_share: Optional[int] = None
    ask3_px: Optional[float] = None
    ask3_share: Optional[int] = None
    ask4_px: Optional[float] = None
    ask4_share: Optional[int] = None
    ask5_px: Optional[float] = None
    ask5_share: Optional[int] = None
    
    source_file: Optional[str] = None
    endianness: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class QuoteQueryParams(BaseModel):
    """查询参数模式"""
    symbol: Optional[str] = Field(None, description="合约筛选")
    exchange_id: Optional[str] = Field(None, description="市场筛选")
    source_ip: Optional[str] = Field(None, description="源IP筛选")
    dest_ip: Optional[str] = Field(None, description="目标IP筛选")
    start_time: Optional[datetime] = Field(None, description="开始时间")
    end_time: Optional[datetime] = Field(None, description="结束时间")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=50, ge=1, le=1000, description="每页数量")
    sort_by: str = Field(default="capture_timestamp", description="排序字段")
    sort_order: str = Field(default="desc", description="排序顺序：asc/desc")


class QuoteListResponse(BaseModel):
    """分页查询响应模式"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    items: list[FuturesQuoteResponse] = Field(..., description="数据列表")


class QuoteStatsResponse(BaseModel):
    """统计信息响应模式"""
    total_count: int = Field(..., description="总记录数")
    symbol_count: int = Field(..., description="合约数量")
    little_endian_count: int = Field(..., description="小端序记录数")
    big_endian_count: int = Field(..., description="大端序记录数")
    earliest_time: Optional[datetime] = Field(None, description="最早时间")
    latest_time: Optional[datetime] = Field(None, description="最新时间")
    file_count: int = Field(..., description="文件数量")

