"""
测试API接口
"""
import pytest

def test_get_quotes(client):
    """测试查询接口"""
    response = client.get("/api/quotes?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "items" in data
    assert isinstance(data["items"], list)

def test_get_quotes_with_symbol(client):
    """测试合约查询接口"""
    response = client.get("/api/quotes?symbol=al2108")
    assert response.status_code == 200
    data = response.json()
    if len(data["items"]) > 0:
        assert data["items"][0]["symbol"] == "al2108"

def test_get_stats(client):
    """测试统计接口"""
    response = client.get("/api/quotes/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_count" in data
    assert isinstance(data["total_count"], int)

def test_upload_invalid_file(client):
    """测试上传非PCAP文件"""
    files = {"file": ("test.txt", b"not a pcap", "text/plain")}
    response = client.post("/api/upload", files=files)
    assert response.status_code == 400
    assert "只支持 .pcap 格式" in response.json()["detail"]
