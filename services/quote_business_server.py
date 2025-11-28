"""
行情数据业务逻辑服务
提供数据保存、查询、统计等功能
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, asc, distinct
from sqlalchemy.sql import and_
from typing import List, Optional, Tuple
from datetime import datetime

from database.futures_quote_model import FuturesQuote
from schemas.quote import (
    FuturesQuoteCreate,
    FuturesQuoteResponse,
    QuoteQueryParams,
    QuoteListResponse,
    QuoteStatsResponse
)
from quote_parser.quote_parser import FuturesQuoteData
from logs.logger import logger


class QuoteService:
    """行情数据服务"""
    @staticmethod
    async def create_quote(
        db: AsyncSession,
        quote_data: FuturesQuoteData
    ) -> FuturesQuote:
        """
        保存单条行情数据
        FuturesQuote: 保存的数据库记录
        """
        quote = FuturesQuote(
            capture_timestamp=quote_data.capture_timestamp,
            source_ip=quote_data.source_ip,
            source_port=quote_data.source_port,
            dest_ip=quote_data.dest_ip,
            dest_port=quote_data.dest_port,

            sequence=quote_data.sequence,
            exchange_id=quote_data.exchange_id,
            channel_id=quote_data.channel_id,
            symbol=quote_data.symbol,

            update_time_h=quote_data.update_time_h,
            update_time_m=quote_data.update_time_m,
            update_time_s=quote_data.update_time_s,
            snap_millisec=quote_data.snap_millisec,

            last_px=quote_data.last_px,
            volume=quote_data.volume,
            turnover=quote_data.turnover,
            open_interest=quote_data.open_interest,

            bid1_px=quote_data.bid1_px,
            bid1_share=quote_data.bid1_share,
            bid2_px=quote_data.bid2_px,
            bid2_share=quote_data.bid2_share,
            bid3_px=quote_data.bid3_px,
            bid3_share=quote_data.bid3_share,
            bid4_px=quote_data.bid4_px,
            bid4_share=quote_data.bid4_share,
            bid5_px=quote_data.bid5_px,
            bid5_share=quote_data.bid5_share,

            ask1_px=quote_data.ask1_px,
            ask1_share=quote_data.ask1_share,
            ask2_px=quote_data.ask2_px,
            ask2_share=quote_data.ask2_share,
            ask3_px=quote_data.ask3_px,
            ask3_share=quote_data.ask3_share,
            ask4_px=quote_data.ask4_px,
            ask4_share=quote_data.ask4_share,
            ask5_px=quote_data.ask5_px,
            ask5_share=quote_data.ask5_share,

            reserve=quote_data.reserve,
            source_file=quote_data.source_file,
            endianness=quote_data.endianness
        )

        db.add(quote)
        await db.flush()
        await db.refresh(quote)
        return quote

    @staticmethod
    async def bulk_create_quotes(
        db: AsyncSession,
        quotes_data: List[FuturesQuoteData]
    ) -> int:
        """
        批量保存行情数据（性能优化）
        int: 成功保存的记录数
        """
        if not quotes_data:
            return 0

        quotes = [
            FuturesQuote(
                capture_timestamp=q.capture_timestamp,
                source_ip=q.source_ip,
                source_port=q.source_port,
                dest_ip=q.dest_ip,
                dest_port=q.dest_port,
                sequence=q.sequence,
                exchange_id=q.exchange_id,
                channel_id=q.channel_id,
                symbol=q.symbol,
                update_time_h=q.update_time_h,
                update_time_m=q.update_time_m,
                update_time_s=q.update_time_s,
                snap_millisec=q.snap_millisec,
                last_px=q.last_px,
                volume=q.volume,
                turnover=q.turnover,
                open_interest=q.open_interest,
                bid1_px=q.bid1_px,
                bid1_share=q.bid1_share,
                bid2_px=q.bid2_px,
                bid2_share=q.bid2_share,
                bid3_px=q.bid3_px,
                bid3_share=q.bid3_share,
                bid4_px=q.bid4_px,
                bid4_share=q.bid4_share,
                bid5_px=q.bid5_px,
                bid5_share=q.bid5_share,
                ask1_px=q.ask1_px,
                ask1_share=q.ask1_share,
                ask2_px=q.ask2_px,
                ask2_share=q.ask2_share,
                ask3_px=q.ask3_px,
                ask3_share=q.ask3_share,
                ask4_px=q.ask4_px,
                ask4_share=q.ask4_share,
                ask5_px=q.ask5_px,
                ask5_share=q.ask5_share,
                reserve=q.reserve,
                source_file=q.source_file,
                endianness=q.endianness
            )
            for q in quotes_data
        ]

        db.add_all(quotes)
        return len(quotes)

    @staticmethod
    async def query_quotes(
        db: AsyncSession,
        params: QuoteQueryParams
    ) -> QuoteListResponse:
        """
        查询行情数据（分页、筛选、排序）
        QuoteListResponse: 分页查询结果
        """
        # 构建查询
        query = select(FuturesQuote)

        # 筛选条件
        conditions = []

        if params.symbol:
            conditions.append(FuturesQuote.symbol == params.symbol)

        if params.exchange_id:
            conditions.append(FuturesQuote.exchange_id == params.exchange_id)

        if params.source_ip:
            conditions.append(FuturesQuote.source_ip == params.source_ip)

        if params.dest_ip:
            conditions.append(FuturesQuote.dest_ip == params.dest_ip)

        if params.start_time:
            conditions.append(FuturesQuote.capture_timestamp >= params.start_time)

        if params.end_time:
            conditions.append(FuturesQuote.capture_timestamp <= params.end_time)

        if conditions:
            query = query.where(and_(*conditions))

        # 总数查询
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # 排序
        order_column = getattr(FuturesQuote, params.sort_by, FuturesQuote.capture_timestamp)
        if params.sort_order.lower() == 'desc':
            query = query.order_by(desc(order_column))
        else:
            query = query.order_by(asc(order_column))

        # 分页
        offset = (params.page - 1) * params.page_size
        query = query.offset(offset).limit(params.page_size)

        # 执行查询
        result = await db.execute(query)
        quotes = result.scalars().all()

        return QuoteListResponse(
            total=total,
            page=params.page,
            page_size=params.page_size,
            items=[FuturesQuoteResponse.model_validate(q) for q in quotes]
        )

    @staticmethod
    async def get_stats(db: AsyncSession) -> QuoteStatsResponse:
        """
        QuoteStatsResponse: 统计信息
        """
        # 总记录数
        total_query = select(func.count(FuturesQuote.id))
        total_result = await db.execute(total_query)
        total_count = total_result.scalar() or 0

        # 合约数量
        symbol_query = select(func.count(distinct(FuturesQuote.symbol)))
        symbol_result = await db.execute(symbol_query)
        symbol_count = symbol_result.scalar() or 0

        # 字节序统计
        le_query = select(func.count(FuturesQuote.id)).where(FuturesQuote.endianness == '<')
        le_result = await db.execute(le_query)
        little_endian_count = le_result.scalar() or 0

        be_query = select(func.count(FuturesQuote.id)).where(FuturesQuote.endianness == '>')
        be_result = await db.execute(be_query)
        big_endian_count = be_result.scalar() or 0

        # 时间范围
        time_query = select(
            func.min(FuturesQuote.capture_timestamp),
            func.max(FuturesQuote.capture_timestamp)
        )
        time_result = await db.execute(time_query)
        time_row = time_result.first()
        earliest_time = time_row[0] if time_row else None
        latest_time = time_row[1] if time_row else None

        # 文件数量
        file_query = select(func.count(distinct(FuturesQuote.source_file)))
        file_result = await db.execute(file_query)
        file_count = file_result.scalar() or 0

        return QuoteStatsResponse(
            total_count=total_count,
            symbol_count=symbol_count,
            little_endian_count=little_endian_count,
            big_endian_count=big_endian_count,
            earliest_time=earliest_time,
            latest_time=latest_time,
            file_count=file_count
        )

    @staticmethod
    async def get_symbols(db: AsyncSession) -> List[str]:
        """
        获取所有合约列表
        """
        query = select(distinct(FuturesQuote.symbol)).order_by(FuturesQuote.symbol)
        result = await db.execute(query)
        symbols = result.scalars().all()
        return list(symbols)