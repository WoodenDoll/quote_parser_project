'''
    行情接口查询
'''

from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
from pathlib import Path
import shutil

from database.db import get_db
from services.quote_business_server import QuoteService
from schemas.quote import QuoteQueryParams, QuoteListResponse, QuoteStatsResponse
from config import settings
from logs.logger import logger

router = APIRouter(prefix="/api", tags=["quotes"])

@router.get("/quotes", response_model=QuoteListResponse)
async def get_quotes(
        symbol: Optional[str] = Query(None, description="合约筛选"),
        exchange_id: Optional[str] = Query(None, description="市场筛选"),
        source_ip: Optional[str] = Query(None, description="源IP筛选"),
        dest_ip: Optional[str] = Query(None, description="目标IP筛选"),
        start_time: Optional[datetime] = Query(None, description="开始时间"),
        end_time: Optional[datetime] = Query(None, description="结束时间"),
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(50, ge=1, le=1000, description="每页数量"),
        sort_by: str = Query("capture_timestamp", description="排序字段"),
        sort_order: str = Query("desc", description="排序顺序"),
        db: AsyncSession = Depends(get_db)
):
    """查询行情数据"""
    params = QuoteQueryParams(
        symbol=symbol,
        exchange_id=exchange_id,
        source_ip=source_ip,
        dest_ip=dest_ip,
        start_time=start_time,
        end_time=end_time,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order
    )
    return await QuoteService.query_quotes(db, params)


@router.get("/quotes/stats", response_model=QuoteStatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """获取统计信息"""
    return await QuoteService.get_stats(db)


@router.get("/symbols", response_model=list[str])
async def get_symbols(db: AsyncSession = Depends(get_db)):
    """获取所有合约列表"""
    return await QuoteService.get_symbols(db)


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "futures_quote_parser"}


@router.post("/upload")
async def upload_pcap(file: UploadFile = File(...)):
    """
    上传PCAP文件到监控目录
    """
    try:
        # 检查文件扩展名
        if not file.filename.lower().endswith('.pcap'):
            raise HTTPException(
                status_code=400,
                detail="只支持 .pcap 格式的文件"
            )
        
        # 获取监控目录路径
        monitor_dir = Path(settings.MONITOR_DIR)
        monitor_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存文件
        file_path = monitor_dir / file.filename
        
        # 检查文件是否已存在
        if file_path.exists():
            raise HTTPException(
                status_code=400,
                detail=f"文件 {file.filename} 已存在"
            )
        
        # 写入文件
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"PCAP文件上传成功: {file.filename}, 大小: {file_path.stat().st_size} bytes")
        
        return {
            "success": True,
            "message": f"文件 {file.filename} 上传成功",
            "filename": file.filename,
            "size": file_path.stat().st_size,
            "path": str(file_path)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传文件失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"上传失败: {str(e)}"
        )

