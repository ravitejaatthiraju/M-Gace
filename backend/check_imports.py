try:
    import torch
    print("Torch OK")
    import cv2
    print("OpenCV OK")
    import librosa
    print("Librosa OK")
    import hachoir
    print("Hachoir OK")
    import fastapi
    print("FastAPI OK")
    import reportlab
    print("ReportLab OK")
    print("ALL IMPORTS OK")
except Exception as e:
    print(f"Import Error: {e}")
