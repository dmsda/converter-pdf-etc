# backend/app/services/image_ops.py
from PIL import Image
import os

def images_to_pdf_logic(list_image_paths, output_path):
    """
    Mengubah gambar jadi PDF dengan kualitas High Definition (HD).
    """
    try:
        images = []
        
        for path in list_image_paths:
            img = Image.open(path)
            
            # Konversi ke RGB
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Kita biarkan ukuran aslinya (pixel by pixel) agar HD
            images.append(img)

        if images:
            first_image = images[0]
            rest_images = images[1:]
            
            # Simpan dengan settingan resolusi tinggi
            first_image.save(
                output_path, 
                "PDF", 
                save_all=True, 
                append_images=rest_images,
                resolution=300.0,  # 300 DPI
                quality=95,        # Kualitas Maksimal
                subsampling=0
            )
            return True
        else:
            return False

    except Exception as e:
        print(f"Error convert image: {e}")
        return False