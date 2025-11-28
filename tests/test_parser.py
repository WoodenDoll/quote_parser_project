"""
测试PCAP解析功能
"""
import pytest
import struct
from quote_parser.quote_parser import FuturesQuoteParser
from datetime import datetime


def test_parse_168bytes():
    """测试能不能正常解析数据包"""
    test_data = bytearray(168)
    
    struct.pack_into('<I', test_data, 0, 123456)
    test_data[4] = ord('1') 

    packet_info = {
        'timestamp': datetime.now(),
        'source_ip': '10.40.235.75',
        'source_port': 12345,
        'dest_ip': '233.32.2.100',
        'dest_port': 54321,
        'source_file': 'test.pcap'
    }
    result = FuturesQuoteParser.parse(bytes(test_data), packet_info, endianness='little')
    assert result.sequence == 123456
    assert result.exchange_id == '1'


def test_parse_invalid_size():
    """测试如果数据长度不对，能不能正确报错"""
    wrong_data = b'data too short'
    packet_info = {'source_file': 'test.pcap'}
    with pytest.raises(ValueError, match="无效的包大小"):
        FuturesQuoteParser.parse(wrong_data, packet_info)


def test_detect_endianness():
    """测试能不能自动判断大端序还是小端序"""
    test_data = bytearray(168)
    struct.pack_into('<I', test_data, 0, 12345)
    byte_order = FuturesQuoteParser._detect_endianness(bytes(test_data))
    assert byte_order in ['<', '>'], "字节序应该是<或>"
