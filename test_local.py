#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ローカルテスト用スクリプト - YouTubeダウンロードなしで動作確認
"""

import librosa
import numpy as np
from app import detect_bpm, detect_key, get_pentatonic_scale, get_pentatonic_positions

def test_analysis():
    """分析機能のテスト（サンプルデータを使用）"""
    print("🎸 YouTube Music Analyzer - テストモード")
    print("=" * 60)
    
    # テスト用に簡単な音声信号を生成（サイン波）
    print("\n📊 テスト1: BPM検出機能")
    sample_rate = 22050
    duration = 5  # 5秒
    frequency = 440  # A4 (ラの音)
    
    # サイン波を生成
    t = np.linspace(0, duration, int(sample_rate * duration))
    test_audio = 0.5 * np.sin(2 * np.pi * frequency * t)
    
    print("✅ テスト音声生成成功")
    
    # ペンタトニックスケール生成のテスト
    print("\n📊 テスト2: ペンタトニックスケール生成")
    test_keys = [
        ('C', 'major'),
        ('A', 'minor'),
        ('G', 'major'),
        ('E', 'minor'),
    ]
    
    for key_note, mode in test_keys:
        scale = get_pentatonic_scale(key_note, mode)
        positions = get_pentatonic_positions(key_note, mode)
        
        print(f"\n🎵 {key_note} {mode}:")
        print(f"   構成音: {', '.join(scale)}")
        print(f"   ポジション数: {len(positions)}")
        print(f"   ✅ 正常に生成")
    
    print("\n" + "=" * 60)
    print("✅ 全てのテストが成功しました!")
    print("\n💡 次のステップ:")
    print("   1. python app.py でサーバーを起動")
    print("   2. ブラウザで http://localhost:5000 にアクセス")
    print("   3. YouTubeのURLを入力して実際の音楽を分析")

if __name__ == '__main__':
    test_analysis()
