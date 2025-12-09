# backend/app/services/pdf_ops.py
from pypdf import PdfWriter
import os

def merge_pdfs_logic(list_file_paths, output_path):
    """
    Fungsi murni untuk menggabungkan PDF.
    Menerima: List lokasi file input, Lokasi output.
    Menghasilkan: File PDF baru di lokasi output.
    """
    merger = PdfWriter()

    try:
        # 1. Loop semua file dan tambahkan ke merger
        for path in list_file_paths:
            merger.append(path)

        # 2. Tulis hasilnya ke file baru
        with open(output_path, "wb") as output_file:
            merger.write(output_file)
        
        # 3. Tutup merger untuk hemat memori
        merger.close()
        return True
    
    except Exception as e:
        print(f"Error saat merging: {e}")
        return False