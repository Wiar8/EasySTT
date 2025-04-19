import os
import whisper
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import tempfile
import shutil
from pathlib import Path

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Create necessary directories
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# Load Whisper model
model = whisper.load_model("base")

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    # Create a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp_file:
        # Save uploaded file to temp file
        shutil.copyfileobj(file.file, temp_file)
        temp_path = temp_file.name

    try:
        # Transcribe the audio file
        result = model.transcribe(temp_path)
        
        # Create SRT file
        srt_content = ""
        for i, segment in enumerate(result["segments"], start=1):
            start_time = segment["start"]
            end_time = segment["end"]
            
            # Convert seconds to SRT time format (HH:MM:SS,mmm)
            start_time_str = f"{int(start_time//3600):02d}:{int((start_time%3600)//60):02d}:{int(start_time%60):02d},{int((start_time%1)*1000):03d}"
            end_time_str = f"{int(end_time//3600):02d}:{int((end_time%3600)//60):02d}:{int(end_time%60):02d},{int((end_time%1)*1000):03d}"
            
            srt_content += f"{i}\n{start_time_str} --> {end_time_str}\n{segment['text'].strip()}\n\n"

        # Save SRT file
        srt_path = f"uploads/{Path(file.filename).stem}.srt"
        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)

        return FileResponse(srt_path, filename=Path(srt_path).name)
    
    finally:
        # Clean up temp file
        os.unlink(temp_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 