# backend/app/services/docx_ops.py
from pdf2docx import Converter
import os
import multiprocessing # Kita butuh ini buat cek jumlah CPU

def pdf_to_word_logic(pdf_path, output_path):
    """
    Mengubah PDF ke Word dengan Multiprocessing (Lebih Cepat).
    """
    try:
        # Inisialisasi Converter
        cv = Converter(pdf_path)
        
        # Hitung jumlah inti CPU di laptop Anda (misal: 4, 8, atau 16)
        # Kita pakai n-1 agar laptop tidak hang total (sisakan 1 otak buat OS)
        cpu_count = multiprocessing.cpu_count()
        workers = max(1, cpu_count - 1)

        print(f"🚀 Memproses PDF dengan {workers} Core CPU...")

        # --- UPDATE: MULTI-PROCESSING & PARAMS ---
        cv.convert(
            output_path, 
            start=0, 
            end=None,
            multi_processing=True, # AKTIFKAN TURBO MODE
            cpu_count=workers      # Jumlah otak yang dipakai
        )
        
        cv.close()
        return True

    except Exception as e:
        print(f"Error convert PDF to Word: {e}")
        return False