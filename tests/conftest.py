"""
测试配置
"""
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    """API"""
    return TestClient(app)

@pytest.fixture
def pcap_path():
    """测试PCAP文件路径"""
    return "monitor_dir/test_data_future_l2.pcap"
