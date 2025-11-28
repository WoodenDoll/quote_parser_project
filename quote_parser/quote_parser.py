"""
解析行情数据，记录到数据库
"""
import struct
from typing import Dict, Optional
from dataclasses import dataclass
from logs.logger import logger
from config import settings


@dataclass
class FuturesQuoteData:
    """期货行情数据对象"""
    # PCAP元数据
    capture_timestamp: any
    source_ip: Optional[str]
    source_port: Optional[int]
    dest_ip: Optional[str]
    dest_port: Optional[int]
    source_file: Optional[str]
    # 行情字段
    sequence: int
    exchange_id: str
    channel_id: int
    symbol: str
    update_time_h: int
    update_time_m: int
    update_time_s: int
    snap_millisec: int
    last_px: float
    volume: int
    turnover: float
    open_interest: float
    # 买卖五档
    bid1_px: float
    bid1_share: int
    bid2_px: float
    bid2_share: int
    bid3_px: float
    bid3_share: int
    bid4_px: float
    bid4_share: int
    bid5_px: float
    bid5_share: int
    ask1_px: float
    ask1_share: int
    ask2_px: float
    ask2_share: int
    ask3_px: float
    ask3_share: int
    ask4_px: float
    ask4_share: int
    ask5_px: float
    ask5_share: int
    reserve: bytes
    endianness: str


class FuturesQuoteParser:
    """
    期货行情数据解析
    """
    STRUCT_SIZE = 168
    _endianness_cache: Dict[str, str] = {}

    @classmethod
    def parse(
            cls,
            payload: bytes,
            metadata: Dict,
            endianness: Optional[str] = None
    ) -> FuturesQuoteData:
        """
        解析期货行情数据
        endianness: 代表字节序 （'auto'/'little'/'big'/None）
        """
        if len(payload) != cls.STRUCT_SIZE:
            raise ValueError(
                f"无效的包大小: {len(payload)}字节"
            )

        endianness_mode = endianness or settings.ENDIANNESS
        if endianness_mode == 'auto':
            source_file = metadata.get('source_file', 'unknown')
            if source_file not in cls._endianness_cache:
                detected = cls._detect_endianness(payload)
                cls._endianness_cache[source_file] = detected
                logger.info(
                    f"文件 [{source_file}] 检测到字节序: "
                    f"{'小端序 (Little-Endian)' if detected == '<' else '大端序 (Big-Endian)'}"
                )

            endian = cls._endianness_cache[source_file]
        elif endianness_mode == 'little':
            endian = '<'
        elif endianness_mode == 'big':
            endian = '>'
        else:
            logger.warning(f"未知的字节序配置: {endianness_mode}")
            endian = '<'

        try:
            return cls._parse_with_endian(payload, metadata, endian)
        except Exception as e:
            logger.error(f"解析行情数据失败: {e}")
            raise

    @staticmethod
    def _detect_endianness(payload: bytes) -> str:
        """
        检测各个属性
        """
        # 小端序解析
        le_score = 0
        try:
            last_px_le = struct.unpack('<d', payload[19:27])[0]
            volume_le = struct.unpack('<I', payload[27:31])[0]
            turnover_le = struct.unpack('<d', payload[31:39])[0]
            open_interest_le = struct.unpack('<d', payload[39:47])[0]

            # 检查价格范围是不是标准的
            # 价格：0.01 ~ 1,000,000
            if 0.01 <= last_px_le <= 1000000:
                le_score += 1

            # 成交量：0 ~ 100,000,000
            if 0 <= volume_le <= 100000000:
                le_score += 1

            # 成交额：0 ~ 1e15（万亿级）
            if 0 <= turnover_le <= 1e15:
                le_score += 1

            # 持仓量：0 ~ 10,000,000
            if 0 <= open_interest_le <= 10000000:
                le_score += 1

        except:
            le_score = 0

        # 大端序的包
        be_score = 0
        try:
            last_px_be = struct.unpack('>d', payload[19:27])[0]
            volume_be = struct.unpack('>I', payload[27:31])[0]
            turnover_be = struct.unpack('>d', payload[31:39])[0]
            open_interest_be = struct.unpack('>d', payload[39:47])[0]

            if 0.01 <= last_px_be <= 1000000:
                be_score += 1

            if 0 <= volume_be <= 100000000:
                be_score += 1

            if 0 <= turnover_be <= 1e15:
                be_score += 1

            if 0 <= open_interest_be <= 10000000:
                be_score += 1

        except:
            be_score = 0

        # 根据得分判断
        if le_score > be_score:
            # logger.debug(f"字节序检测：小端序 (得分 {le_score}/{be_score})")
            return '<'
        elif be_score > le_score:
            # logger.debug(f"字节序检测：大端序 (得分 {be_score}/{le_score})")
            return '>'
        else:
            # 得分相同或都无效，默认小端序（x86架构更常见）
            logger.warning(
                f"字节序无法明确判断 (得分 {le_score}/{be_score})，默认使用小端序"
            )
            return '<'

    @staticmethod
    def _parse_with_endian(
            payload: bytes,
            metadata: Dict,
            endian: str
    ) -> FuturesQuoteData:
        """
        使用指定字节序解析数据
        endian: '<' (小端) 或 '>' (大端)
        """
        # 基础字段
        sequence = struct.unpack(f'{endian}I', payload[0:4])[0]
        exchange_id = chr(payload[4])
        channel_id = payload[5]

        # symbol字段：8字节，右填充0
        symbol_bytes = payload[6:14]
        symbol = symbol_bytes.decode('ascii', errors='ignore').rstrip('\x00 ')

        # 时间字段
        update_time_h = payload[14]
        update_time_m = payload[15]
        update_time_s = payload[16]
        snap_millisec = struct.unpack(f'{endian}H', payload[17:19])[0]

        # 价格和成交信息
        last_px = struct.unpack(f'{endian}d', payload[19:27])[0]
        volume = struct.unpack(f'{endian}I', payload[27:31])[0]
        turnover = struct.unpack(f'{endian}d', payload[31:39])[0]
        open_interest = struct.unpack(f'{endian}d', payload[39:47])[0]

        # 买卖五档盘口
        bid_data = []
        ask_data = []

        # 买盘五档
        for i in range(5):
            bid_offset = 47 + i * 12
            bid_px = struct.unpack(f'{endian}d', payload[bid_offset:bid_offset + 8])[0]
            bid_share = struct.unpack(f'{endian}I', payload[bid_offset + 8:bid_offset + 12])[0]
            bid_data.append((bid_px, bid_share))
        # 卖盘五档
        for i in range(5):
            ask_offset = 107 + i * 12
            ask_px = struct.unpack(f'{endian}d', payload[ask_offset:ask_offset + 8])[0]
            ask_share = struct.unpack(f'{endian}I', payload[ask_offset + 8:ask_offset + 12])[0]
            ask_data.append((ask_px, ask_share))

        reserve = payload[167:168]

        return FuturesQuoteData(
            # 元数据
            capture_timestamp=metadata.get('timestamp'),
            source_ip=metadata.get('source_ip'),
            source_port=metadata.get('source_port'),
            dest_ip=metadata.get('dest_ip'),
            dest_port=metadata.get('dest_port'),
            source_file=metadata.get('source_file'),

            # 行情字段
            sequence=sequence,
            exchange_id=exchange_id,
            channel_id=channel_id,
            symbol=symbol,
            update_time_h=update_time_h,
            update_time_m=update_time_m,
            update_time_s=update_time_s,
            snap_millisec=snap_millisec,
            last_px=last_px,
            volume=volume,
            turnover=turnover,
            open_interest=open_interest,

            # 买卖五档
            bid1_px=bid_data[0][0],
            bid1_share=bid_data[0][1],
            bid2_px=bid_data[1][0],
            bid2_share=bid_data[1][1],
            bid3_px=bid_data[2][0],
            bid3_share=bid_data[2][1],
            bid4_px=bid_data[3][0],
            bid4_share=bid_data[3][1],
            bid5_px=bid_data[4][0],
            bid5_share=bid_data[4][1],
            ask1_px=ask_data[0][0],
            ask1_share=ask_data[0][1],
            ask2_px=ask_data[1][0],
            ask2_share=ask_data[1][1],
            ask3_px=ask_data[2][0],
            ask3_share=ask_data[2][1],
            ask4_px=ask_data[3][0],
            ask4_share=ask_data[3][1],
            ask5_px=ask_data[4][0],
            ask5_share=ask_data[4][1],

            reserve=reserve,
            endianness=endian
        )

    @staticmethod
    def validate_payload(payload: bytes) -> bool:
        """
        验证STRUCT_SIZE是不是168个字节
        """
        if len(payload) != FuturesQuoteParser.STRUCT_SIZE:
            return False

