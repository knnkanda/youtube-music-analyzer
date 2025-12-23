#!/bin/bash
# YouTube Music Analyzer - インストールスクリプト

echo "🎸 YouTube Music Analyzer - セットアップ開始"
echo ""

# FFmpegのインストールチェック
echo "📦 FFmpegのインストール確認中..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpegがインストールされていません"
    echo "以下のコマンドでインストールしてください:"
    echo ""
    echo "Ubuntu/Debian: sudo apt-get install -y ffmpeg"
    echo "macOS: brew install ffmpeg"
    echo ""
    read -p "今すぐインストールを試みますか? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        if [[ "$OSTYPE" == "linux-gnu"* ]]; then
            sudo apt-get update
            sudo apt-get install -y ffmpeg
        elif [[ "$OSTYPE" == "darwin"* ]]; then
            brew install ffmpeg
        fi
    fi
else
    echo "✅ FFmpegがインストールされています"
fi

# Pythonバージョンチェック
echo ""
echo "🐍 Pythonバージョン確認中..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python $python_version を使用します"

# 仮想環境の作成
echo ""
echo "📦 Python仮想環境を作成中..."
python3 -m venv venv

# 仮想環境のアクティベート
echo "🔧 仮想環境をアクティベート中..."
source venv/bin/activate

# パッケージのインストール
echo ""
echo "📥 必要なパッケージをインストール中..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✅ セットアップ完了!"
echo ""
echo "🚀 アプリケーションを起動するには:"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "その後、ブラウザで http://localhost:5000 にアクセスしてください"
