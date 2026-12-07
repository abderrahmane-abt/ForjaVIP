#!/usr/bin/env python3
"""
Forja Video Downloader Server
Receives download requests from browser extension via HTTP API
"""

import os
import sys
import re
import subprocess
import shutil
import json
from urllib.parse import urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn  # <--- IMPORT ADDED
import time

# --- NEW THREADED SERVER CLASS ---
class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    """Handle requests in a separate thread."""
    pass
# -----------------------------------

class ForjaDownloader:
    
    def __init__(self):
        self.headers = {
            'Referer': 'https://forja.ma/',
            'Origin': 'https://forja.ma',
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    
    def check_dependencies(self):
        """Check if required tools are installed"""
        missing = []
        
        if not shutil.which('yt-dlp'):
            missing.append('yt-dlp')
        
        if not shutil.which('ffmpeg'):
            missing.append('ffmpeg')
        
        return missing
    
    def extract_video_info(self, url):
        """Extract video ID and verify token from URL"""
        try:
            parsed = urlparse(url)
            
            # Extract video ID from path (e.g., /vod/SNRT/84611/...)
            video_id_match = re.search(r'SNRT/(\d+)', parsed.path)
            video_id = video_id_match.group(1) if video_id_match else None
            
            # Extract verify token from query string
            token_match = re.search(r'verify=([^&]+)', parsed.query)
            verify_token = token_match.group(1) if token_match else None
            
            return video_id, verify_token
            
        except Exception as e:
            print(f"Error parsing URL: {e}")
            return None, None
            
    def _send_log(self, wfile, log_type, message_data):
        """Helper to send a JSON log line to the client stream"""
        try:
            if isinstance(message_data, dict):
                entry = {'type': log_type, **message_data}
            else:
                entry = {'type': log_type, 'message': message_data}
                
            wfile.write(json.dumps(entry).encode('utf-8') + b'\n')
        except Exception as e:
            # Connection is likely closed by the client
            print(f"Failed to write to stream: {e}")
            raise  # Re-raise to stop the download loop
    
    def download_video_streaming(self, m3u8_url, output_file, quality, wfile):
        """Download video using yt-dlp and stream progress to wfile"""
        try:
            # 1. Extract video info
            video_id, verify_token = self.extract_video_info(m3u8_url)
            
            if not video_id:
                self._send_log(wfile, 'error', 'Could not extract video ID from URL')
                return
            
            # 2. Determine output filename
            if not output_file:
                output_file = f"forja_{video_id}"
            
            # Remove .mp4 extension if present (yt-dlp will add it)
            if output_file.endswith('.mp4'):
                output_file = output_file[:-4]
            
            downloaded_file = f"{output_file}.mp4"
            
            # 3. Print info to console and send to client
            print("\n" + "="*60)
            print("🎬 Forja Video Downloader")
            print("="*60)
            print(f"📹 Video ID: {video_id}")
            if verify_token:
                print(f"🔑 Token: ...{verify_token[-15:]}")
            print(f"💾 Output: {downloaded_file}")
            print(f"🎯 Quality: {quality}")
            print("="*60 + "\n")
            
            self._send_log(wfile, 'info', f"🎬 Starting download for Video ID: {video_id}")
            self._send_log(wfile, 'info', f"💾 Saving to: {downloaded_file}")
            self._send_log(wfile, 'info', f"🎯 Quality: {quality}")
            
            # 4. Build format string for yt-dlp
            if quality == 'best':
                format_string = 'bestvideo+bestaudio/best'
            elif quality == 'worst':
                format_string = 'worstvideo+worstaudio/worst'
            else:
                # Use height-based selection for 1080p, 720p, etc.
                format_string = f'bestvideo[height<={quality}]+bestaudio/best[height<={quality}]'
            
            # 5. Build yt-dlp command
            cmd = [
                'yt-dlp',
                '--add-header', f'Referer:{self.headers["Referer"]}',
                '--add-header', f'Origin:{self.headers["Origin"]}',
                '--add-header', f'User-Agent:{self.headers["User-Agent"]}',
                '-f', format_string,
                '-o', f'{output_file}.%(ext)s',
                '--merge-output-format', 'mp4',
                '--no-warnings',
                '--progress', # Explicitly request progress
                '--progress-template', '%(progress._percent_str)s of %(progress._total_bytes_str)s at %(progress._speed_str)s',
                m3u8_url
            ]
            
            print("⬇️  Streaming download...\n")
            self._send_log(wfile, 'info', '⬇️ yt-dlp process started...')
            
            # 6. Run yt-dlp with Popen to capture live output
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, # Merge stdout and stderr
                text=True,
                encoding='utf-8',
                bufsize=1 # Line-buffered
            )
            
            # 7. Read output line by line and send to client
            for line in iter(process.stdout.readline, ''):
                if line:
                    print(line.strip()) # Also print to console
                    self._send_log(wfile, 'progress', line.strip())
            
            process.stdout.close()
            return_code = process.wait()
            
            # 8. Check if download was successful
            if return_code == 0 and os.path.exists(downloaded_file):
                size_mb = os.path.getsize(downloaded_file) / (1024 * 1024)
                print("\n" + "="*60)
                print("✅ SUCCESS!")
                print(f"📁 File: {downloaded_file}")
                print(f"📦 Size: {size_mb:.1f} MB")
                print("="*60 + "\n")
                
                success_data = {
                    'file': downloaded_file,
                    'size_mb': round(size_mb, 1),
                    'video_id': video_id
                }
                self._send_log(wfile, 'success', success_data)
                
            else:
                print("\n❌ ERROR: Download failed (yt-dlp non-zero exit code)")
                self._send_log(wfile, 'error', 'Download failed. Check console for yt-dlp errors.')
                
        except Exception as e:
            # Catch broken pipes or other errors
            print(f"\n❌ ERROR during download stream: {e}")
            try:
                self._send_log(wfile, 'error', f'Server Error: {str(e)}')
            except:
                pass # Client already disconnected


class DownloadHandler(BaseHTTPRequestHandler):
    downloader = ForjaDownloader()
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_POST(self):
        """Handle download requests"""
        if self.path == '/download':
            try:
                # 1. Read and validate request body
                content_length = int(self.headers['Content-Length'])
                body = self.rfile.read(content_length)
                data = json.loads(body.decode('utf-8'))
                
                url = data.get('url')
                filename = data.get('filename', '')
                quality = data.get('quality', 'best')
                
                if not url:
                    self.send_json_response(400, {
                        'success': False,
                        'error': 'Missing URL parameter'
                    })
                    return
            
            except json.JSONDecodeError:
                self.send_json_response(400, {
                    'success': False,
                    'error': 'Invalid JSON'
                })
                return
            except Exception as e:
                # Catch other pre-flight errors
                self.send_json_response(500, {
                    'success': False,
                    'error': str(e)
                })
                return

            # 2. If validation passed, send streaming headers
            self.send_response(200)
            self.send_header('Content-Type', 'application/x-ndjson') # Newline-delimited JSON
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # 3. Call the streaming download function
            try:
                print(f"\n📥 New download request from extension:")
                print(f"   URL: {url[:80]}...")
                print(f"   Filename: {filename or 'auto'}")
                print(f"   Quality: {quality}")
                
                self.downloader.download_video_streaming(
                    url, filename, quality, self.wfile
                )
            except Exception as e:
                # This will catch broken pipes if client disconnects
                print(f"Client disconnected during stream: {e}")
            
        elif self.path == '/status':
            # Health check endpoint
            self.send_json_response(200, {
                'status': 'running',
                'version': '1.0.0'
            })
        
        else:
            self.send_json_response(404, {
                'success': False,
                'error': 'Endpoint not found'
            })
    
    def send_json_response(self, status_code, data):
        """Send a single, non-streaming JSON response with CORS"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def log_message(self, format, *args):
        """Custom log format"""
        return  # Suppress default logs


def main():
    """Start the download server"""
    
    # Check dependencies
    downloader = ForjaDownloader()
    missing = downloader.check_dependencies()
    
    if missing:
        print(f"❌ ERROR: Missing required tools: {', '.join(missing)}\n")
        print("Install with:")
        if 'yt-dlp' in missing:
            print("  pip install yt-dlp")
        if 'ffmpeg' in missing:
            print("  sudo apt install ffmpeg  (Linux)")
            print("  brew install ffmpeg      (macOS)")
            print("  choco install ffmpeg     (Windows)")
        sys.exit(1)
    
    # Server configuration
    HOST = 'localhost'
    PORT = 8765
    
    # Create server
    # --- MODIFIED TO USE THREADED SERVER ---
    server = ThreadedHTTPServer((HOST, PORT), DownloadHandler)
    # ----------------------------------------
    
    print("="*60)
    print("🚀 Forja Download Server (Multi-Threaded)") # <--- Updated title
    print("="*60)
    print(f"📡 Server running on http://{HOST}:{PORT}")
    print(f"📁 Downloads will be saved in: {os.getcwd()}")
    print("\n💡 Tips:")
    print("   • Keep this terminal open while using the extension")
    print("   • Videos are saved to the current directory")
    print("   • Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
        server.shutdown()
        sys.exit(0)


if __name__ == "__main__":
    main()