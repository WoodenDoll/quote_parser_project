"""
PCAP文件解析
使用PyShark库解析PCAP文件，提取UDP数据包
"""

import pyshark
from typing import Generator, Dict, Optional
from datetime import datetime
from pathlib import Path
from logs.logger import logger


class PacketData:
    """初始化包数据"""
    def __init__(
            self,
            payload: bytes,
            timestamp: datetime,
            source_ip: str,
            source_port: int,
            dest_ip: str,
            dest_port: int,
            source_file: str
    ):
        self.payload = payload
        self.timestamp = timestamp
        self.source_ip = source_ip
        self.source_port = source_port
        self.dest_ip = dest_ip
        self.dest_port = dest_port
        self.source_file = source_file

    def to_metadata(self) -> Dict:
        """转换为元数据字典"""
        return {
            'timestamp': self.timestamp,
            'source_ip': self.source_ip,
            'source_port': self.source_port,
            'dest_ip': self.dest_ip,
            'dest_port': self.dest_port,
            'source_file': self.source_file
        }


class PcapParser:
    """
    PCAP文件解析
    """
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

        if not self.file_path.exists():
            raise FileNotFoundError(f"PCAP文件不存在: {file_path}")

        if not self.file_path.is_file():
            raise ValueError(f"不是有效的文件: {file_path}")

        logger.info(f"PCAP包名称: {self.file_path.name}")

    def parse(self, display_filter: str = "udp") -> Generator[PacketData, None, None]:
        """
        解析PCAP文件（仅解析udp包），返回数据包（生成器）
        支持IP分片重组
        """
        logger.info(f"开始解析PCAP文件: {self.file_path.name}")

        package_count = 0
        valid_package_count = 0
        fragment_count = 0

        try:
            # 打开PCAP文件，读取数据包文件
            # 显式配置IP分片重组，确保能正确处理超过MTU的UDP包
            pcap_Data = pyshark.FileCapture(
                str(self.file_path),
                display_filter=display_filter,
                use_json=True,
                include_raw=True,
                override_prefs={
                    'ip.defragment': 'TRUE',        # 启用IP分片重组
                    'ip.check_checksum': 'FALSE'    # 跳过校验和检查（提高性能）
                }
            )

            for package in pcap_Data:
                package_count += 1

                # 检测是否是重组后的分片包
                is_reassembled = self._check_if_reassembled(package)
                if is_reassembled:
                    fragment_count += 1

                # 提取UDP包中的原始payload字节
                payload = self._extract_udp_payload(package)

                if payload:
                    try:
                        timestamp = self._extract_timestamp(package)
                        source_ip = package.ip.src if hasattr(package, 'ip') else "unknown"
                        dest_ip = package.ip.dst if hasattr(package, 'ip') else "unknown"
                        source_port = int(package.udp.srcport) if hasattr(package, 'udp') else 0
                        dest_port = int(package.udp.dstport) if hasattr(package, 'udp') else 0
                        valid_package_count += 1

                        yield PacketData(
                            payload=payload,
                            timestamp=timestamp,
                            source_ip=source_ip,
                            source_port=source_port,
                            dest_ip=dest_ip,
                            dest_port=dest_port,
                            source_file=self.file_path.name
                        )

                    except Exception as e:
                        logger.warning(f"提取包元数据失败 (包#{package_count}): {e}")
                        continue

            pcap_Data.close()

            logger.info(
                f"PCAP解析成功: {self.file_path.name}, "
                f"总数量={package_count}, 有效数量={valid_package_count}, "
                f"重组分片包={fragment_count}"
            )
        except Exception as e:
            logger.error(f"PCAP解析失败: {self.file_path.name}, 错误: {e}")
            raise

    def _check_if_reassembled(self, packet) -> bool:
        """
        检测数据包是否是重组后的分片包
        """
        try:
            if not hasattr(packet, 'ip'):
                return False
            
            # 检查IP层是否有分片相关信息
            # Wireshark在重组后会保留分片信息
            if hasattr(packet, 'ip.reassembled.data'):
                return True
            
            # 检查是否存在分片标志
            if hasattr(packet.ip, 'flags_mf') or hasattr(packet.ip, 'frag_offset'):
                more_fragments = getattr(packet.ip, 'flags_mf', '0') == '1'
                frag_offset = int(getattr(packet.ip, 'frag_offset', 0))
                
                if more_fragments or frag_offset > 0:
                    logger.debug(
                        f"检测到IP分片: offset={frag_offset}, "
                        f"more_fragments={more_fragments}, "
                        f"src={packet.ip.src}, dst={packet.ip.dst}"
                    )
                    return True
            
            return False
            
        except Exception as e:
            logger.debug(f"分片检测失败: {e}")
            return False

    def _extract_udp_payload(self, packet) -> Optional[bytes]:
        """
        从数据包中安全提取UDP包中提取原始二进制数据，没有则返回None
        本身数据格式：53:48:46:49，解析成53484649
        支持分片重组后的大包
        """
        try:
            if not hasattr(packet, 'udp'):
                return None

            payload_hex = packet.udp.payload.replace(':', '')
            payload_bytes = bytes.fromhex(payload_hex)
            
            if len(payload_bytes) > 0:
                # 如果payload特别大（可能是重组后的），记录日志
                if len(payload_bytes) > 1500:  # 超过标准MTU
                    logger.info(
                        f"检测到大UDP包（可能是重组后的分片）: "
                        f"size={len(payload_bytes)} bytes, "
                        f"src={packet.ip.src if hasattr(packet, 'ip') else 'unknown'}:"
                        f"{packet.udp.srcport if hasattr(packet, 'udp') else 'unknown'}"
                    )
                return payload_bytes
            
            return None
            
        except AttributeError:
            return None
        except Exception as e:
            logger.debug(f"提取UDP包数据失败: {e}")
            return None


    def _extract_timestamp(self, package) -> datetime:
        """
        从PCAP包中提取时间戳（微秒精度）
        """
        try:
            #从wireshark捕获的时间戳
            timestamp_float = float(package.sniff_timestamp)
            return datetime.fromtimestamp(timestamp_float)
        except Exception as e:
            logger.warning(f"提取时间戳失败，使用当前时间: {e}")
            return datetime.now()

    @staticmethod
    def validate_file(file_path: str) -> bool:
        """
        验证是否是有效的PCAP文件
        """
        try:
            path = Path(file_path)
            if not path.exists() or not path.is_file():
                return False

            # 检查文件扩展名是否正确
            if path.suffix.lower() not in ['.pcap']:
                return False

            # 尝试读取文件头，来判断是大端还是小端
            with open(path, 'rb') as f:
                file_header = f.read(4)
                valid_headers = [
                    b'\xd4\xc3\xb2\xa1',  # 小端序
                    b'\xa1\xb2\xc3\xd4',  # 大端序
                ]
                return file_header in valid_headers
        except Exception as e:
            logger.debug(f"PCAP文件头验证失败: {e}")
            return False

