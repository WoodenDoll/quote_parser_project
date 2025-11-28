#!/bin/bash
# 生成HTML格式的测试报告

REPORT_DIR="test_reports"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
HTML_REPORT="${REPORT_DIR}/test_report_${TIMESTAMP}.html"

mkdir -p ${REPORT_DIR}

echo "=========================================="
echo "生成HTML测试报告..."
echo "=========================================="
echo ""

# 运行测试并生成HTML报告
pytest -v -k "not (test_get_quotes or test_get_stats)" \
    --html=${HTML_REPORT} \
    --self-contained-html \
    --tb=short

TEST_RESULT=$?

echo ""
echo "=========================================="
if [ $TEST_RESULT -eq 0 ]; then
    echo "✅ 测试通过"
else
    echo "❌ 测试失败"
fi
echo "=========================================="
echo ""
echo "📊 HTML报告已生成: ${HTML_REPORT}"
echo ""
echo "查看报告:"
echo "  open ${HTML_REPORT}  (macOS)"
echo "  或直接用浏览器打开该文件"
echo ""

exit $TEST_RESULT

