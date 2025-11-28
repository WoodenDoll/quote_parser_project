
############单独调试时使用############

#!/bin/bash
# 运行pytest测试

echo "行情解包自动化测试开始！！！"
echo ""

if ! docker ps | grep -q "backend"; then
    echo "⚠️  请保证docker的服务是启动状态！！！"
    echo ""
fi

echo "测试正式开始运行。。。"
echo ""

pytest -v -k "not (test_get_quotes or test_get_stats)"

exit_code=$?

echo ""
if [ $exit_code -eq 0 ]; then
    echo "✅ 测试通过"
else
    echo "❌ 测试失败"
fi

exit $exit_code
