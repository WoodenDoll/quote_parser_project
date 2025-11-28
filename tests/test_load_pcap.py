"""
测试PCAP文件加载
"""
import pytest
from pathlib import Path
from scripts.load_pcap import load_pcap_file

@pytest.mark.asyncio
async def test_load_pcap_file_not_exist():
    """测试加载不存在的文件应该返回False"""
    result = await load_pcap_file("not_exist.pcap")
    assert result == False, "不存在的文件应该返回False"

def test_pcap_file_exists(pcap_path):
    """检查测试PCAP文件是否存在"""
    path = Path(pcap_path)
    if not path.exists():
        pytest.skip("测试PCAP文件不存在")
    assert path.exists()
    assert path.suffix == ".pcap"
