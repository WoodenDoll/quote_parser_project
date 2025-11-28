#!/bin/bash
# 自动化部署脚本

set -e  # 遇到错误立即退出

echo "======================================"
echo "期货行情解析系统 - 部署脚本"
echo "======================================"

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: 未安装Docker"
    echo "请先安装Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: 未安装Docker Compose"
    exit 1
fi

echo "✅ Docker环境检查通过"

# 进入项目根目录
cd "$(dirname "$0")/.."

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p monitor_dir runtime_logs

# 停止旧容器
echo "🛑 停止旧容器..."
docker-compose -f docker/docker-compose.yml down || true

# 构建镜像
echo "🔨 构建Docker镜像..."
docker-compose -f docker/docker-compose.yml build

# 启动服务
echo "🚀 启动服务..."
docker-compose -f docker/docker-compose.yml up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
docker-compose -f docker/docker-compose.yml ps

# 健康检查
echo "🏥 执行健康检查..."
if curl -f http://localhost:8000/api/health > /dev/null 2>&1; then
    echo "✅ 后端服务正常"
else
    echo "⚠️  后端服务可能未就绪，请稍后检查"
fi

echo ""
echo "======================================"
echo "✅ 部署完成！"
echo "======================================"
echo ""
echo "服务地址:"
echo "  - API文档: http://localhost:8000/docs"
echo "  - API地址: http://localhost:8000/api"
echo "  - 数据库: localhost:5432"
echo ""
echo "使用方法:"
echo "  1. 将PCAP文件放入monitor_dir目录"
echo "  2. 访问API文档查看数据"
echo "  3. 使用/api/quotes接口查询数据"
echo ""
echo "查看日志:"
echo "  docker-compose -f docker/docker-compose.yml logs -f backend"
echo ""
echo "停止服务:"
echo "  docker-compose -f docker/docker-compose.yml down"
echo "======================================"

