import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image
import numpy as np

# Configuration
UPLOAD_DIR = Path("uploads")
PROCESSED_DIR = Path("processed")
UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

def save_upload_file(upload_file, media_type: str) -> Path:
    """Saves the uploaded file to disk."""
    file_path = UPLOAD_DIR / upload_file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return file_path

def resize_image(file_path: Path, size=(1024, 1024)) -> Path:
    """Resizes image for standard analysis."""
    try:
        with Image.open(file_path) as img:
            img = img.convert("RGB")
            img.thumbnail(size, Image.Resampling.LANCZOS)
            output_path = PROCESSED_DIR / f"resized_{file_path.name}"
            img.save(output_path)
            return output_path
    except Exception as e:
        print(f"Error resizing image: {e}")
        return file_path

def extract_audio_from_video(video_path: Path) -> Path:
    """Extracts audio from video using ffmpeg."""
    output_path = PROCESSED_DIR / f"{video_path.stem}.wav"
    # ffmpeg -i input.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 output.wav
    command = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        str(output_path)
    ]
    try:
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return output_path
    except subprocess.CalledProcessError:
        print("Error extracting audio. ffmpeg might not be installed or file is invalid.")
        return None
    except FileNotFoundError:
        print("ffmpeg not found in PATH.")
        return None

def extract_frames(video_path: Path, fps=1) -> Path:
    """Extracts frames from video at 1 FPS."""
    frame_dir = PROCESSED_DIR / f"{video_path.stem}_frames"
    frame_dir.mkdir(exist_ok=True)
    
    command = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vf", f"fps={fps}",
        str(frame_dir / "frame_%04d.jpg")
    ]
    try:
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return frame_dir
    except Exception:
        return None
