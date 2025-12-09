# backend/app/main.py
import shutil
import os
import uuid
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware 
from apscheduler.schedulers.asyncio import AsyncIOScheduler # <--- Import Scheduler

# Import Services
from app.services.pdf_ops import merge_pdfs_logic
from app.services.image_ops import images_to_pdf_logic
from app.services.docx_ops import pdf_to_word_logic # <--- Import Baru
from app.services.cleanup import delete_old_files # <--- Import Robot Pembersih

# Setup Folder
UPLOAD_DIR = "storage/uploads"
RESULT_DIR = "storage/processed"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

# --- KONFIGURASI LIFESPAN (EVENT STARTUP & SHUTDOWN) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = AsyncIOScheduler()
    
    # --- UBAH DISINI (Ganti 'minutes' jadi 'seconds') ---
    # Cek folder Upload setiap 10 detik, hapus file yg usianya > 6 detik
    scheduler.add_job(delete_old_files, 'interval', minutes=30, args=[UPLOAD_DIR, 60])
    
    # Cek folder Hasil setiap 60 menit (ini biarkan saja)
    scheduler.add_job(delete_old_files, 'interval', minutes=30, args=[RESULT_DIR, 60])
    
    scheduler.start()
    print("🤖 Robot Pembersih: AKTIF")
    
    yield
    scheduler.shutdown()
    print("🤖 Robot Pembersih: ISTIRAHAT")

# Inisialisasi App dengan Lifespan
app = FastAPI(lifespan=lifespan)

# --- KONFIGURASI CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "online", "features": ["Merge PDF", "Image to PDF", "Auto Cleanup"]}

# ==========================================
# ENDPOINT: MERGE PDF
# ==========================================
@app.post("/merge-pdf")
async def merge_pdf(files: List[UploadFile] = File(...)):
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Upload minimal 2 file PDF.")

    saved_paths = []
    try:
        for file in files:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext != ".pdf":
                raise HTTPException(status_code=400, detail=f"File {file.filename} bukan PDF!")
            
            unique_name = f"{uuid.uuid4()}{ext}"
            file_path = os.path.join(UPLOAD_DIR, unique_name)
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal upload: {str(e)}")

    output_filename = f"merged_{uuid.uuid4()}.pdf"
    output_path = os.path.join(RESULT_DIR, output_filename)
    
    success = merge_pdfs_logic(saved_paths, output_path)

    if not success:
         raise HTTPException(status_code=500, detail="Gagal menggabungkan PDF.")

    return {
        "status": "success",
        "filename": output_filename,
        "download_url": f"http://127.0.0.1:8000/download/{output_filename}" 
    }

# ==========================================
# ENDPOINT: IMAGE TO PDF
# ==========================================
@app.post("/image-to-pdf")
async def image_to_pdf(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="Tidak ada gambar diupload.")

    saved_paths = []
    try:
        for file in files:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in [".jpg", ".jpeg", ".png"]:
                raise HTTPException(status_code=400, detail=f"File {file.filename} bukan gambar (JPG/PNG)!")
            
            unique_name = f"{uuid.uuid4()}{ext}"
            file_path = os.path.join(UPLOAD_DIR, unique_name)
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal upload: {str(e)}")

    output_filename = f"images_converted_{uuid.uuid4()}.pdf"
    output_path = os.path.join(RESULT_DIR, output_filename)
    
    success = images_to_pdf_logic(saved_paths, output_path)

    if not success:
         raise HTTPException(status_code=500, detail="Gagal mengonversi gambar.")

    return {
        "status": "success",
        "filename": output_filename,
        "download_url": f"http://127.0.0.1:8000/download/{output_filename}" 
    }
    
# ==========================================
# ENDPOINT: PDF TO WORD (BARU)
# ==========================================
@app.post("/pdf-to-word")
async def pdf_to_word(files: List[UploadFile] = File(...)):
    # Validasi: Hanya boleh upload 1 file saja (library ini memproses per file)
    if len(files) != 1:
        raise HTTPException(status_code=400, detail="Fitur ini hanya memproses 1 file PDF per upload.")

    file = files[0]

    # Validasi ekstensi
    ext = os.path.splitext(file.filename)[1].lower()
    if ext != ".pdf":
        raise HTTPException(status_code=400, detail="File harus berupa PDF!")

    try:
        unique_name = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_name)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal upload: {str(e)}")

    # Output file ekstensi .docx
    output_filename = f"converted_{uuid.uuid4()}.docx"
    output_path = os.path.join(RESULT_DIR, output_filename)

    # Panggil Logic
    success = pdf_to_word_logic(file_path, output_path)

    if not success:
         raise HTTPException(status_code=500, detail="Gagal mengubah PDF ke Word.")

    # Media type untuk Word: application/vnd.openxmlformats-officedocument.wordprocessingml.document
    # Tapi pakai 'application/octet-stream' juga aman biar browser langsung download.
    return {
        "status": "success",
        "filename": output_filename,
        "download_url": f"http://127.0.0.1:8000/download/{output_filename}" 
    }

# ==========================================
# GENERAL: DOWNLOAD
# ==========================================
@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(RESULT_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(path=file_path, filename=filename, media_type='application/pdf')
    else:
        raise HTTPException(status_code=404, detail="File tidak ditemukan")