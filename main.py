import os
import math
import subprocess
from yt_dlp import YoutubeDL

def get_video_duration(filename):
    """
    Get duration in seconds using ffprobe (part of ffmpeg).
    """
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", filename],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT
        )
        return float(result.stdout)
    except Exception as e:
        print(f"Error getting duration: {e}")
        return 0

def download_video(youtube_url, output_filename="full_video.mp4"):
    """
    Downloads the video using yt-dlp.
    """
    print(f"--- Downloading: {youtube_url} ---")
    
    # Check if file already exists to skip download if retrying
    if os.path.exists(output_filename):
        print(f"Found existing file {output_filename}, skipping download...")
        return output_filename

    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_filename,
        'quiet': False,
        'no_warnings': True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([youtube_url])
        print("Download complete.")
        return output_filename
    except Exception as e:
        print(f"Error downloading video: {e}")
        return None

def split_video_ffmpeg(input_file, chunk_length_min=25):
    """
    Splits video using FFmpeg (Instant Stream Copy).
    """
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} not found.")
        return

    print(f"--- Processing Video Split ({chunk_length_min} min chunks) ---")
    
    duration = get_video_duration(input_file)
    if duration == 0:
        print("Could not determine video duration.")
        return

    chunk_length_sec = chunk_length_min * 60
    total_chunks = math.ceil(duration / chunk_length_sec)
    
    base_name = os.path.splitext(input_file)[0]
    
    for i in range(total_chunks):
        start_time = i * chunk_length_sec
        output_name = f"{base_name}_part{i+1}.mp4"
        
        print(f"Exporting Part {i+1}/{total_chunks} -> {output_name}")
        
        # FFmpeg command to slice without re-encoding (-c copy)
        # This is extremely fast and prevents quality loss
        cmd = [
            "ffmpeg", 
            "-i", input_file,
            "-ss", str(start_time),       # Start time
            "-t", str(chunk_length_sec),  # Duration of chunk
            "-c", "copy",                 # Copy stream (no re-encode)
            "-y",                         # Overwrite if exists
            "-loglevel", "error",         # Reduce terminal noise
            output_name
        ]
        
        subprocess.run(cmd)

    print("--- Splitting Complete ---")

def main():
    # Configuration
    youtube_link = input("Enter YouTube Link: ").strip()
    chunk_minutes = 25
    temp_filename = "full_video.mp4"
    
    # 1. Download
    downloaded_file = download_video(youtube_link, temp_filename)
    
    # 2. Split
    if downloaded_file:
        split_video_ffmpeg(downloaded_file, chunk_minutes)

if __name__ == "__main__":
    main()