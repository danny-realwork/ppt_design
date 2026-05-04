#!/bin/bash
# Workshop Slide Designer 웹 서버 시작 스크립트

cd "$(dirname "$0")/.."
export PYTHONPATH="/Users/danny/Desktop/PPT초안어플:$PYTHONPATH"

echo "============================================================"
echo "Workshop Slide Designer - Web Server"
echo "============================================================"
echo ""
echo "🚀 웹 서버 시작 중..."
echo "   URL: http://localhost:8000"
echo ""
echo "브라우저에서 위 주소를 열어 사용하세요."
echo "종료하려면: Ctrl+C"
echo ""
echo "============================================================"
echo ""

python3 -m uvicorn mvp.web_server:app --reload --host 0.0.0.0 --port 8000
