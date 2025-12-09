# backend/app/services/cleanup.py
import os
import time
import logging

# Setup logging agar kita tahu kapan robot bekerja
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CLEANUP_BOT")

def delete_old_files(folder_path: str, age_in_minutes: int = 60):
    """
    Menghapus file di dalam folder yang usianya lebih dari X menit.
    """
    # Waktu sekarang dalam detik
    now = time.time()
    # Konversi menit ke detik
    age_in_seconds = age_in_minutes * 60
    
    deleted_count = 0

    # Cek apakah folder ada
    if not os.path.exists(folder_path):
        return

    # Loop semua file di dalam folder
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        # Skip jika itu folder (kita cuma hapus file)
        if not os.path.isfile(file_path):
            continue

        # Cek umur file
        file_age = os.path.getmtime(file_path)
        
        # Jika umur file < (waktu sekarang - batas waktu) -> HAPUS
        if file_age < (now - age_in_seconds):
            try:
                os.remove(file_path)
                deleted_count += 1
                logger.info(f"🗑️ Menghapus file tua: {filename}")
            except Exception as e:
                logger.error(f"❌ Gagal menghapus {filename}: {e}")

    if deleted_count > 0:
        logger.info(f"✅ Selesai bersih-bersih di {folder_path}. Total hapus: {deleted_count} file.")