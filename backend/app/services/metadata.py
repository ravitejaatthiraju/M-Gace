import os
from pathlib import Path
from PIL import Image, ExifTags
from hachoir.parser import createParser
from hachoir.metadata import extractMetadata
from datetime import datetime

def extract_exif(image_path: Path) -> dict:
    """Extracts EXIF data from images."""
    exif_data = {}
    try:
        with Image.open(image_path) as img:
            raw_exif = img.getexif()
            if not raw_exif:
                return {}
            for tag, value in raw_exif.items():
                tag_name = ExifTags.TAGS.get(tag, tag)
                exif_data[tag_name] = str(value)
    except Exception as e:
        print(f"Error reading EXIF: {e}")
    return exif_data

def extract_file_metadata(file_path: Path) -> dict:
    """Extracts general metadata using Hachoir (good for video/audio)."""
    metadata_dict = {}
    try:
        parser = createParser(str(file_path))
        if not parser:
            return {}
        metadata = extractMetadata(parser)
        if not metadata:
            return {}
        for line in metadata.exportPlaintext():
            if ":" in line:
                key, value = line.split(":", 1)
                metadata_dict[key.strip()] = value.strip()
    except Exception as e:
        print(f"Error reading file metadata: {e}")
    return metadata_dict

def check_metadata_anomalies(media_type: str, exif: dict, general_meta: dict) -> dict:
    """Checks for common manipulation traces."""
    anomalies = []
    forensic_notes = []

    # 1. Check for Software traces
    software_keys = ["Software", "ProcessingSoftware"]
    for key in software_keys:
        val = exif.get(key, "") or general_meta.get(key, "")
        if val:
            if "Adobe" in val or "Photoshop" in val or "GIMP" in val:
                anomalies.append("Editing software signature detected.")
                forensic_notes.append(f"Software trace found: {val}")

    # 2. Check EXIF vs File dates (Simple heuristic)
    # DateTimeOriginal is often the key
    date_original = exif.get("DateTimeOriginal")
    if date_original:
        # Format is typically YYYY:MM:DD HH:MM:SS
        forensic_notes.append(f"Original Creation Date: {date_original}")
    
    # 3. Missing EXIF for images (Suspicious for 'original' photos)
    if media_type == "image" and not exif:
        anomalies.append("Missing EXIF data.")
        forensic_notes.append("No EXIF data found. Image might be stripped or synthetic.")

    return {
        "metadata_anomaly": len(anomalies) > 0,
        "anomalies": anomalies,
        "forensic_notes": "; ".join(forensic_notes) if forensic_notes else "No significant anomalies found."
    }
