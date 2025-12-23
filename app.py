#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Music Analyzer - BPM & Key Detection with Pentatonic Scale Display
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import os
import tempfile
import librosa
import numpy as np
import yt_dlp
import logging

# PyInstallerでビルドされた場合のテンプレートパス設定
if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    app = Flask(__name__, template_folder=template_folder)
else:
    app = Flask(__name__)

CORS(app)

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 音名の定義
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def download_youtube_audio(url):
    """YouTubeから音声をダウンロード"""
    try:
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, 'youtube_audio.mp3')
        
        ydl_opts = {
            'format': 'bestaudio/best',
            # postprocessorsを削除し、ダウンロードのみを行う
            'outtmpl': output_path.replace('.mp3', '') + '.%(ext)s',  # 拡張子を保持
            'quiet': True,
            'no_warnings': True,
        }

        # FFmpegのパスを自動検出して設定
        import shutil
        ffmpeg_binary = shutil.which('ffmpeg')
        if ffmpeg_binary:
            ffmpeg_dir = os.path.dirname(ffmpeg_binary)
            ydl_opts['ffmpeg_location'] = ffmpeg_dir
            logger.info(f"FFmpeg directory detected: {ffmpeg_dir}")
        else:
            # フォールバック: 一般的なパスを確認
            common_paths = ['/opt/homebrew/bin', '/usr/local/bin', '/usr/bin']
            for path in common_paths:
                if os.path.exists(os.path.join(path, 'ffmpeg')):
                    ydl_opts['ffmpeg_location'] = path
                    logger.info(f"FFmpeg directory found in fallback: {path}")
                    break
        
        logger.info(f"Downloading audio from: {url}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # 実際にダウンロードされたファイルを探す (拡張子が不明なため)
        base_path = output_path.replace('.mp3', '')
        actual_path = None
        for file in os.listdir(temp_dir):
            if file.startswith('youtube_audio') and file != 'youtube_audio.mp3': # temp file prefix match
                 # より厳密には base_path のファイル名部分と一致するか確認
                 if os.path.join(temp_dir, file).startswith(base_path):
                     actual_path = os.path.join(temp_dir, file)
                     break
        
        if not actual_path:
             raise Exception("Downloaded file not found")

        logger.info(f"Audio downloaded to: {actual_path}")
        return actual_path
    except Exception as e:
        logger.error(f"Error downloading audio: {str(e)}")
        raise

def detect_bpm(audio_path):
    """BPMを検出"""
    try:
        y, sr = librosa.load(audio_path, duration=120)  # 最初の2分を分析
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        return float(tempo)
    except Exception as e:
        logger.error(f"Error detecting BPM: {str(e)}")
        raise

def detect_key(audio_path):
    """キーを検出（クロマ特徴量ベース）"""
    try:
        y, sr = librosa.load(audio_path, duration=120)
        
        # クロマ特徴量を抽出
        chromagram = librosa.feature.chroma_cqt(y=y, sr=sr)
        
        # 各音の平均強度を計算
        chroma_vals = np.sum(chromagram, axis=1)
        
        # 最も強い音をキーとして判定
        key_index = int(np.argmax(chroma_vals))
        key_note = NOTE_NAMES[key_index]
        
        # メジャー/マイナーの判定（簡易版）
        # 3度の音（メジャー: +4半音、マイナー: +3半音）の強度を比較
        major_third_index = (key_index + 4) % 12
        minor_third_index = (key_index + 3) % 12
        
        is_major = chroma_vals[major_third_index] > chroma_vals[minor_third_index]
        mode = 'major' if is_major else 'minor'
        
        return {
            'note': key_note,
            'mode': mode,
            'full_key': f"{key_note} {mode}"
        }
    except Exception as e:
        logger.error(f"Error detecting key: {str(e)}")
        raise

def get_pentatonic_scale(key_note, mode):
    """ペンタトニックスケールの音程を取得"""
    root_index = NOTE_NAMES.index(key_note)
    
    if mode == 'major':
        # メジャーペンタトニック: ルート, 2度, 3度, 5度, 6度
        intervals = [0, 2, 4, 7, 9]
    else:
        # マイナーペンタトニック: ルート, 短3度, 4度, 5度, 短7度
        intervals = [0, 3, 5, 7, 10]
    
    scale_notes = [NOTE_NAMES[(root_index + interval) % 12] for interval in intervals]
    return scale_notes

def get_pentatonic_positions(key_note, mode):
    """ギター指板上の5つのペンタトニックポジションを生成"""
    scale_notes = get_pentatonic_scale(key_note, mode)
    root_index = NOTE_NAMES.index(key_note)
    
    # 6弦から1弦までの開放弦の音程
    open_strings = [4, 9, 2, 7, 11, 4]  # E, A, D, G, B, E (半音単位)
    string_names = ['E', 'A', 'D', 'G', 'B', 'E']
    
    positions = []
    
    # 5つのポジション（CAGED System的に）
    position_roots = [0, 2, 5, 7, 9]  # ルート音の位置
    
    for pos_num, start_fret in enumerate(position_roots, 1):
        position = {
            'position_number': pos_num,
            'start_fret': start_fret,
            'strings': []
        }
        
        for string_idx, open_note in enumerate(open_strings):
            string_data = {
                'string_number': 6 - string_idx,
                'string_name': string_names[string_idx],
                'notes': []
            }
            
            # 各弦で12フレットまでチェック
            for fret in range(max(0, start_fret - 2), min(start_fret + 5, 13)):
                note_index = (open_note + fret) % 12
                note_name = NOTE_NAMES[note_index]
                
                if note_name in scale_notes:
                    is_root = note_name == key_note
                    string_data['notes'].append({
                        'fret': fret,
                        'note': note_name,
                        'is_root': is_root
                    })
            
            position['strings'].append(string_data)
        
        positions.append(position)
    
    return positions

@app.route('/')
def index():
    """メインページ"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """YouTube URLを分析"""
    try:
        data = request.get_json()
        youtube_url = data.get('url')
        
        if not youtube_url:
            return jsonify({'error': 'YouTube URLが必要です'}), 400
        
        logger.info(f"Analyzing: {youtube_url}")
        
        # 音声をダウンロード
        audio_path = download_youtube_audio(youtube_url)
        
        # BPM検出
        bpm = detect_bpm(audio_path)
        logger.info(f"BPM detected: {bpm}")
        
        # キー検出
        key_info = detect_key(audio_path)
        logger.info(f"Key detected: {key_info['full_key']}")
        
        # ペンタトニックスケール生成
        pentatonic_notes = get_pentatonic_scale(key_info['note'], key_info['mode'])
        pentatonic_positions = get_pentatonic_positions(key_info['note'], key_info['mode'])
        
        # 一時ファイルを削除
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        return jsonify({
            'success': True,
            'bpm': round(bpm, 1),
            'key': key_info,
            'pentatonic_notes': pentatonic_notes,
            'pentatonic_positions': pentatonic_positions
        })
        
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
