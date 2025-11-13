from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS 
import yt_dlp
import os
import glob
import time
import threading
import json

app = Flask(__name__)
CORS(app)

# Ensure downloads directory exists
os.makedirs('downloads', exist_ok=True)

# Global progress tracking
download_progress = {}
progress_lock = threading.Lock()

# Download cancellation tracking
current_download = None
download_cancelled = False

# Download history storage
download_history = []

def build_format_string(video_quality, audio_quality, format_type):
    """Build yt-dlp format string based on user preferences"""
    
    # Handle audio-only formats
    if format_type == 'mp3':
        if audio_quality == 'best':
            return 'bestaudio/best'
        elif audio_quality == 'worst':
            return 'worstaudio/worst'
        else:
            # Extract bitrate from string like "320kbps"
            bitrate = audio_quality.replace('kbps', '')
            return f'bestaudio[abr<={bitrate}]/bestaudio/best'
    
    # Handle video formats
    if video_quality == 'best' and audio_quality == 'best':
        return 'bestvideo+bestaudio/best'
    elif video_quality == 'worst' and audio_quality == 'worst':
        return 'worstvideo+worstaudio/worst'
    
    # Build video quality selector
    video_selector = ""
    if video_quality == 'best':
        video_selector = "bestvideo"
    elif video_quality == 'worst':
        video_selector = "worstvideo"
    else:
        # Extract resolution from string like "1080p"
        resolution = video_quality.replace('p', '')
        video_selector = f"bestvideo[height<={resolution}]"
    
    # Build audio quality selector
    audio_selector = ""
    if audio_quality == 'best':
        audio_selector = "bestaudio"
    elif audio_quality == 'worst':
        audio_selector = "worstaudio"
    else:
        # Extract bitrate from string like "320kbps"
        bitrate = audio_quality.replace('kbps', '')
        audio_selector = f"bestaudio[abr<={bitrate}]"
    
    # Combine video and audio
    combined_format = f"{video_selector}+{audio_selector}"
    
    # Add fallbacks
    fallbacks = "bestvideo+bestaudio/best"
    
    return f"{combined_format}/{fallbacks}"

def get_file_extension(format_type):
    """Get file extension based on format type"""
    extensions = {
        'mp4': 'mp4',
        'mp3': 'mp3',
        'webm': 'webm'
    }
    return extensions.get(format_type, 'mp4')

def progress_hook(d):
    """Progress hook for yt-dlp to track download progress"""
    global download_progress, download_cancelled
    
    # Check if download was cancelled
    if download_cancelled:
        raise Exception("Download cancelled by user")
    
    if d['status'] == 'downloading':
        # Extract download info
        total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
        downloaded_bytes = d.get('downloaded_bytes', 0)
        speed = d.get('speed', 0)
        eta = d.get('eta', 0)
        
        # Calculate percentages and format sizes
        if total_bytes > 0:
            percent = (downloaded_bytes / total_bytes) * 100
        else:
            percent = 0
            
        # Format file sizes
        def format_bytes(bytes_size):
            if bytes_size == 0:
                return "0 B"
            size = bytes_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} TB"
        
        def format_speed(speed_bytes):
            if speed_bytes == 0:
                return "0 B/s"
            return format_bytes(speed_bytes) + "/s"
        
        # Store progress info
        progress_info = {
            'status': 'downloading',
            'percent': round(percent, 1),
            'total_size': format_bytes(total_bytes),
            'downloaded_size': format_bytes(downloaded_bytes),
            'speed': format_speed(speed),
            'eta': eta if eta else 'Unknown'
        }
        
        # Store in global progress dict (you could use a session ID here)
        with progress_lock:
            download_progress['current'] = progress_info
    
    elif d['status'] == 'finished':
        # Format bytes function for finished status
        def format_bytes(bytes_size):
            if bytes_size == 0:
                return "0 B"
            size = bytes_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} TB"
        
        with progress_lock:
            download_progress['current'] = {
                'status': 'finished',
                'percent': 100,
                'total_size': format_bytes(d.get('total_bytes', 0)),
                'downloaded_size': format_bytes(d.get('downloaded_bytes', 0)),
                'speed': '0 B/s',
                'eta': 0
            }

@app.route('/download', methods=['POST'])
def download_video():
    global current_download, download_cancelled
    
    data = request.get_json()
    video_url = data.get('url')
    video_quality = data.get('videoQuality', '720p')
    audio_quality = data.get('audioQuality', 'best')
    format_type = data.get('format', 'mp4')
    music_only = data.get('musicOnly', False)

    if not video_url:
        return jsonify({'error': 'URL is required'}), 400
    
    # Reset cancellation flag
    download_cancelled = False

    try:
        # Override format for music-only downloads
        if music_only:
            format_type = 'mp3'
            format_string = 'bestaudio/best'
        
        # Build format string based on user preferences
        if not music_only:
            format_string = build_format_string(video_quality, audio_quality, format_type)
        
        # Configure yt-dlp to download and get the filename
        ydl_opts = {
            'outtmpl': f'downloads/%(title)s.{get_file_extension(format_type)}', # Save files to a 'downloads' folder
            'format': format_string,
            'socket_timeout': 600,
            'noplaylist': True,  # Only download single video, not playlist
            'extract_flat': False,
            'progress_hooks': [progress_hook],  # Add progress tracking
            # Add headers and user agent to bypass restrictions
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            },
            # Additional options to handle restrictions
            'no_check_certificate': True,
            'ignoreerrors': False,
            'logtostderr': False,
            'quiet': True,
            'no_warnings': True,
            'extractor_retries': 3,
            'fragment_retries': 3,
            'retries': 3
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            current_download = ydl
            try:
                info = ydl.extract_info(video_url, download=True)
                filename = ydl.prepare_filename(info)
            except Exception as inner_e:
                # If the first attempt fails, try with alternative options
                print(f"First attempt failed: {inner_e}")
                ydl_opts_alt = ydl_opts.copy()
                ydl_opts_alt.update({
                    'format': 'best[height<=720]/best',  # Lower quality fallback
                    'http_headers': {
                        'User-Agent': 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
                    }
                })
                
                with yt_dlp.YoutubeDL(ydl_opts_alt) as ydl_alt:
                    info = ydl_alt.extract_info(video_url, download=True)
                    filename = ydl_alt.prepare_filename(info)

        # Clean up filename for web access
        clean_filename = os.path.basename(filename)
        
        # Add to download history
        history_entry = {
            'title': info.get('title', 'Unknown Title'),
            'filename': clean_filename,
            'url': video_url,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'format': format_type,
            'music_only': music_only,
            'size': os.path.getsize(filename) if os.path.exists(filename) else 0
        }
        download_history.append(history_entry)
        
        # For now, just confirm it worked and send back the filename
        return jsonify({
            'message': 'Download successful!', 
            'filename': clean_filename,
            'title': info.get('title', 'Unknown Title'),
            'music_only': music_only
        })

    except Exception as e:
        # Clean up error message by removing ANSI escape codes
        error_msg = str(e)
        import re
        # Remove ANSI escape sequences like [0;31m and [0m
        error_msg = re.sub(r'\x1b\[[0-9;]*m', '', error_msg)
        # Clean up common error patterns
        error_msg = error_msg.replace('ERROR: ', '').replace('ERROR:', '')
        
        return jsonify({'error': error_msg}), 500

@app.route('/progress')
def get_progress():
    """Get current download progress"""
    with progress_lock:
        return jsonify(download_progress.get('current', {
            'status': 'idle',
            'percent': 0,
            'total_size': '0 B',
            'downloaded_size': '0 B',
            'speed': '0 B/s',
            'eta': 0
        }))

@app.route('/cancel', methods=['POST'])
def cancel_download():
    """Cancel current download"""
    global download_cancelled, current_download
    
    download_cancelled = True
    if current_download:
        try:
            current_download.close()
        except:
            pass
        current_download = None
    
    return jsonify({'message': 'Download cancelled'})

@app.route('/history')
def get_history():
    """Get download history"""
    return jsonify(download_history)

@app.route('/')
def index():
    """Serve the main menu page"""
    return send_from_directory('.', 'main.html')

@app.route('/downloads/<filename>')
def download_file(filename):
    """Serve downloaded files"""
    try:
        return send_from_directory('downloads', filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404

@app.route('/cleanup', methods=['POST'])
def cleanup_old_files():
    """Clean up files older than 1 hour"""
    try:
        current_time = time.time()
        one_hour_ago = current_time - 3600  # 1 hour in seconds
        
        deleted_count = 0
        for file_path in glob.glob('downloads/*'):
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getmtime(file_path)
                if file_age > one_hour_ago:
                    os.remove(file_path)
                    deleted_count += 1
        
        return jsonify({'message': f'Cleaned up {deleted_count} old files'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)