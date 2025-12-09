# ⚡ PDF Engine - Modern Document Processor

Aplikasi web fullstack untuk memanipulasi dokumen PDF secara instan. Dibangun dengan fokus pada performa, keamanan privasi, dan antarmuka modern (Glassmorphism).

![Project Status](https://img.shields.io/badge/status-active-success)
![License](https://img.shields.io/badge/license-MIT-blue)

## 🌟 Fitur Utama

* **📑 Merge PDF:** Menggabungkan banyak file PDF menjadi satu dokumen rapi.
* **🖼️ Image to PDF (HD):** Konversi foto (JPG/PNG) ke PDF dengan mempertahankan kualitas asli (300 DPI) tanpa kompresi.
* **📝 PDF to Word:** Mengubah dokumen PDF menjadi format Word (.docx) yang bisa diedit.
* **🧹 Auto-Cleanup:** Sistem pembersih otomatis (Background Scheduler) yang menghapus file setiap 60 menit untuk menjaga kebersihan server.
* **🎨 Modern UI:** Desain responsif dengan tema Glassmorphism yang elegan.

## 🛠️ Teknologi yang Digunakan

**Backend (Python):**
* **FastAPI:** Framework modern super cepat untuk API.
* **APScheduler:** Untuk manajemen tugas otomatis (cron jobs).
* **Pillow (PIL):** Manipulasi gambar presisi tinggi.
* **pdf2docx:** Konversi dokumen cerdas.

**Frontend (JavaScript):**
* **Vue.js 3:** Framework UI reaktif.
* **Vite:** Build tool generasi baru.
* **Axios:** HTTP Client.
* **CSS3:** Custom Glassmorphism styling & Responsive Design.

## 🚀 Cara Menjalankan (Localhost)

Ikuti langkah ini untuk menjalankan proyek di komputer Anda.

### 1. Clone Repository
```bash
git clone [https://github.com/username-anda/pdf-engine.git](https://github.com/username-anda/pdf-engine.git)
cd pdf-engine