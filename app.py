from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import yt_dlp
import json

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            formats = []
            for f in info.get('formats', []):
                # Filter for video+audio or distinct video streams if needed
                # For simplicity, we'll list formats that have both or just video
                # We want to present user with quality options.
                # yt-dlp formats can be complex. Let's simplify for the user.
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                     formats.append({
                        'format_id': f['format_id'],
                        'ext': f['ext'],
                        'resolution': f.get('resolution') or f'{f.get("width")}x{f.get("height")}',
                        'filesize': f.get('filesize'),
                        'note': f.get('format_note', '')
                    })
            
            # Sort formats by resolution if possible, or just reverse
            formats.reverse()

            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration'),
                'formats': formats
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download')
def download_video():
    url = request.args.get('url')
    format_id = request.args.get('format_id')

    if not url or not format_id:
        return "Missing URL or format_id", 400

    try:
        # We will stream the download using yt-dlp to stdout and pipe it to the response
        # However, yt-dlp is best used to download to file. 
        # Streaming directly to client via Flask is tricky with yt-dlp python lib.
        # A common approach is to let yt-dlp download to a temp file or stream via stdout.
        # For a robust "progress bar" on the frontend, we need the file size.
        
        # Let's try to stream via a generator
        
        def generate():
            # This is a simplified streaming approach. 
            # In a real production app, you might download to a temp file first 
            # or use a more complex piping mechanism.
            # Here we will use yt-dlp to stream to stdout, but capturing that in python 
            # and yielding it is complex.
            
            # ALTERNATIVE: Use yt-dlp to download to a temporary file, 
            # then stream that file to the user, then delete it.
            # This ensures we have the file and can serve it reliably.
            
            import tempfile
            import os
            import time
            
            # Create a temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
                temp_path = tmp_file.name
            
            ydl_opts = {
                'format': format_id,
                'outtmpl': temp_path,
                'quiet': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            # Now stream the file
            with open(temp_path, 'rb') as f:
                data = f.read(4096)
                while data:
                    yield data
                    data = f.read(4096)
            
            # Clean up
            os.remove(temp_path)

        # To get a real filename
        ydl_opts_meta = {'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts_meta) as ydl:
            info = ydl.extract_info(url, download=False)
            filename = f"{info['title']}.mp4"
            # Sanitize filename
            filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c==' ' or c=='.']).rstrip()

        return Response(stream_with_context(generate()), headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Content-Type': 'video/mp4'
        })

    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
