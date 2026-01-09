from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import shutil
import uuid

from app.models.schemas import AnalysisResult, HealthCheck
from app.services.preprocessing import save_upload_file, resize_image, extract_audio_from_video, extract_frames
from app.services.metadata import extract_exif, extract_file_metadata, check_metadata_anomalies
from app.services.image_analysis import analyzer as image_analyzer
from app.services.video_analysis import video_analyzer
from app.services.audio_analysis import audio_analyzer
from app.services.scoring import scorer
from app.services.llm_handler import llm_handler
from app.services.report_generator import report_generator

app = FastAPI(
    title="M-GACE API",
    description="Multimodal GenAI-Powered Media Credibility Engine API",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, lock this down
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static mounts
Path("uploads").mkdir(exist_ok=True)
Path("processed").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/processed", StaticFiles(directory="processed"), name="processed")
app.mount("/reports", StaticFiles(directory="reports"), name="reports")

@app.get("/health", response_model=HealthCheck)
async def health_check():
    return {"status": "healthy"}

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_media(file: UploadFile = File(...)):
    print(f"--- Starting Analysis for {file.filename} ---")
    # 1. Save File
    c_type = file.content_type or ""
    file_path = save_upload_file(file, c_type)
    media_type = "image"
    if "video" in c_type:
        media_type = "video"
    elif "audio" in c_type:
        media_type = "audio"
    
    # 2. Preprocessing & Metadata
    metadata_anomalies = {}
    exif = {}
    
    if media_type == "image":
        processed_path = resize_image(file_path)
        exif = extract_exif(file_path)
        general_meta = {} # Skip hachoir for images to avoid hanging
        metadata_check = check_metadata_anomalies("image", exif, general_meta)
    elif media_type == "video":
        processed_path = file_path 
        general_meta = extract_file_metadata(file_path)
        metadata_check = check_metadata_anomalies("video", {}, general_meta)
    elif media_type == "audio":
        processed_path = file_path
        general_meta = extract_file_metadata(file_path)
        metadata_check = check_metadata_anomalies("audio", {}, general_meta)
    else:
        raise HTTPException(status_code=400, detail="Unsupported media type")
    
    print("STEP 2: Metadata Extracted. Starting AI Analysis...")
    # 3. AI Analysis
    image_score = 0.0
    video_score = 0.0
    audio_score = 0.0
    heatmaps = []
    
    if media_type == "image":
        res = image_analyzer.analyze(processed_path)
        image_score = res.get("fake_score", 0.0)
        
        # Generate Forensics Heatmap (ELA)
        heatmap_path = image_analyzer.generate_gradcam(file_path, Path("processed"))
        if heatmap_path:
            heatmaps.append(f"/processed/{heatmap_path.name}")
        
    elif media_type == "video":
        # Extract Frames & Audio
        frames_dir = extract_frames(file_path)
        audio_path = extract_audio_from_video(file_path)
        
        # Analyze Video
        if frames_dir:
            v_res = video_analyzer.analyze_video(file_path, frames_dir)
            video_score = v_res.get("fake_score", 0.0)
        
        # Analyze Audio
        if audio_path:
            a_res = audio_analyzer.analyze_audio(audio_path)
            audio_score = a_res.get("fake_score", 0.0)
            
    elif media_type == "audio":
        a_res = audio_analyzer.analyze_audio(file_path)
        audio_score = a_res.get("fake_score", 0.0)
    
    print("STEP 3: AI Analysis Complete. Calculating Score...")
    # 4. Scoring
    # Metadata Penalty
    metadata_penalty = 10.0 if metadata_check.get("metadata_anomaly") else 0.0
    
    score_res = scorer.calculate_score(
        image_score=image_score,
        video_score=video_score,
        audio_score=audio_score,
        metadata_penalty=metadata_penalty,
        media_type=media_type
    )
    
    print("STEP 4: Scoring Complete. Generating LLM Report...")
    # 5. LLM Explanation
    llm_context = {
        "score": score_res["score"],
        "classification": score_res["classification"],
        "anomalies": metadata_check.get("anomalies", [])
    }
    llm_res = llm_handler.generate_report_text(llm_context)
    
    print("STEP 5: LLM Report Generated. Creating PDF...")
    # 6. Report Generation
    report_data = {
        "credibility_score": score_res["score"],
        "classification": score_res["classification"],
        "explanation": llm_res["plain_language"],
        "metadata": metadata_check
    }
    report_filename = f"report_{uuid.uuid4()}.pdf"
    report_path = report_generator.generate_report(report_data, filename=report_filename)
    
    print("--- Analysis Complete. Returning Response ---")
    return {
        "credibility_score": score_res["score"],
        "classification": score_res["classification"],
        "heatmaps": heatmaps,
        "explanation": llm_res["plain_language"],
        "legal_report_url": f"/reports/{report_filename}",
        "breakdown": score_res["breakdown"],
        "metadata_anomalies": metadata_check.get("anomalies", [])
    }
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True)
