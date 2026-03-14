#!/usr/bin/env python3
import os
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import mimetypes

class PlaylistHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.playlist_dir = "/home/ohmego/Music/Playlists"
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/playlists':
            self.serve_playlist_list()
        elif path.startswith('/api/playlist/'):
            filename = path.split('/')[-1]
            self.serve_playlist_file(filename)
        else:
            super().do_GET()
    
    def serve_playlist_list(self):
        try:
            if not os.path.exists(self.playlist_dir):
                self.send_error(404, "Playlist directory not found")
                return
            
            playlists = []
            for file in os.listdir(self.playlist_dir):
                if file.endswith(('.m3u', '.pls', '.m3u8')):
                    playlists.append({'name': file})
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(playlists).encode())
            
        except Exception as e:
            self.send_error(500, f"Error reading playlists: {str(e)}")
    
    def serve_playlist_file(self, filename):
        try:
            file_path = os.path.join(self.playlist_dir, filename)
            
            if not os.path.exists(file_path):
                self.send_error(404, f"Playlist file not found: {filename}")
                return
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(content.encode())
            
        except Exception as e:
            self.send_error(500, f"Error reading playlist file: {str(e)}")

if __name__ == '__main__':
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, PlaylistHandler)
    print("Vintage Music Player server running on http://localhost:8000")
    print("Playlist directory: /home/ohmego/Music/Playlists")
    httpd.serve_forever()
