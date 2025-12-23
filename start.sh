#!/bin/bash
# YouTube Music Analyzer - 起動スクリプト

echo "🎸 YouTube Music Analyzer"
echo "================================"
echo ""

# Pythonのバージョン確認
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3がインストールされていません"
    exit 1
fi

# FFmpegの確認
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpegがインストールされていません"
    echo "以下のコマンドでインストールしてください:"
    echo ""
    echo "Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "macOS: brew install ffmpeg"
    echo ""
    read -p "続行しますか? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 必要なパッケージの確認
echo "📦 必要なパッケージを確認中..."
PYTHON_CMD="python3"
PIP_CMD="pip"
if [ -d "venv" ]; then
    PYTHON_CMD="./venv/bin/python3"
    PIP_CMD="./venv/bin/pip"
fi

if ! $PYTHON_CMD -c "import flask" 2>/dev/null; then
    echo "⚠️  必要なパッケージがインストールされていません"
    echo "インストールを開始します..."
    $PIP_CMD install -r requirements.txt
fi

echo ""
echo "✅ 準備完了!"
echo ""
echo "🚀 サーバーを起動しています..."
echo ""
echo "📍 ブラウザで以下のURLにアクセスしてください:"
echo "   http://localhost:5001"
echo ""
echo "⏹  停止するには Ctrl+C を押してください"
echo ""
echo "================================"
echo ""

# Flaskアプリを起動
if [ -d "venv" ]; then
    ./venv/bin/python3 app.py
else
    python3 app.py
fi
