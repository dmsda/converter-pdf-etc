<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'

// --- STATE ---
const mode = ref('merge') 
const files = ref([])
const status = ref('') 
const downloadUrl = ref('')
const errorMessage = ref('')
const isDragOver = ref(false) // Untuk efek Drag & Drop

// --- COMPUTED ---
const title = computed(() => {
  if (mode.value === 'merge') return 'Gabung PDF'
  if (mode.value === 'image') return 'Image ke PDF'
  if (mode.value === 'word') return 'PDF ke Word'
})

const description = computed(() => {
  if (mode.value === 'merge') return 'Satukan banyak file PDF menjadi satu dokumen rapi.'
  if (mode.value === 'image') return 'Konversi tumpukan foto (JPG/PNG) menjadi satu PDF.'
  if (mode.value === 'word') return 'Ubah dokumen PDF menjadi file Word (.docx) yang bisa diedit.'
})

const apiEndpoint = computed(() => {
  if (mode.value === 'merge') return 'http://127.0.0.1:8000/merge-pdf'
  if (mode.value === 'image') return 'http://127.0.0.1:8000/image-to-pdf'
  if (mode.value === 'word') return 'http://127.0.0.1:8000/pdf-to-word'
})

const acceptedFiles = computed(() => mode.value === 'image' ? '.jpg, .jpeg, .png' : '.pdf')

// --- FUNGSI ---
const switchMode = (newMode) => {
  mode.value = newMode
  resetState()
}

const resetState = () => {
  files.value = []
  status.value = ''
  downloadUrl.value = ''
  errorMessage.value = ''
}

const handleFileChange = (event) => {
  files.value = Array.from(event.target.files)
  status.value = ''
}

// Fitur Drag & Drop
const handleDrop = (event) => {
  isDragOver.value = false
  files.value = Array.from(event.dataTransfer.files)
  status.value = ''
}

const removeFile = (index) => {
  files.value.splice(index, 1)
}

const processFiles = async () => {
  if (files.value.length < 1) return errorMessage.value = "Pilih file dulu!"
  if (mode.value === 'merge' && files.value.length < 2) return errorMessage.value = "Minimal 2 file untuk digabungkan."
  if (mode.value === 'word' && files.value.length > 1) return errorMessage.value = "Fitur Word hanya untuk 1 file per proses."

  status.value = 'uploading'
  errorMessage.value = ''
  
  const formData = new FormData()
  files.value.forEach(file => formData.append('files', file))

  try {
    const response = await axios.post(apiEndpoint.value, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    status.value = 'success'
    downloadUrl.value = response.data.download_url
  } catch (error) {
    status.value = 'error'
    errorMessage.value = "Error: " + (error.response?.data?.detail || "Gagal memproses.")
  }
}
</script>

<template>
  <div class="main-wrapper">
    <div class="bg-shape shape-1"></div>
    <div class="bg-shape shape-2"></div>

    <div class="glass-card">
      <header>
        <div class="logo">⚡ PDF Engine</div>
        <p class="subtitle">Tools PDF modern untuk produktivitas Anda.</p>
      </header>

      <nav class="tabs">
        <button :class="{ active: mode === 'merge' }" @click="switchMode('merge')">
          <span class="icon">📑</span> Merge
        </button>
        <button :class="{ active: mode === 'image' }" @click="switchMode('image')">
          <span class="icon">🖼️</span> IMG to PDF
        </button>
        <button :class="{ active: mode === 'word' }" @click="switchMode('word')">
          <span class="icon">📝</span> PDF to Word
        </button>
      </nav>

      <main class="content">
        <h2>{{ title }}</h2>
        <p class="desc">{{ description }}</p>

        <div 
          class="upload-zone" 
          :class="{ 'drag-active': isDragOver }"
          @dragover.prevent="isDragOver = true"
          @dragleave.prevent="isDragOver = false"
          @drop.prevent="handleDrop"
        >
          <input type="file" multiple :accept="acceptedFiles" @change="handleFileChange" id="fileInput"/>
          <label for="fileInput">
            <div class="icon-large">📂</div>
            <p><strong>Klik untuk pilih file</strong> atau tarik file ke sini</p>
            <span class="info">Support: {{ acceptedFiles }}</span>
          </label>
        </div>

        <transition-group name="list" tag="div" class="file-list" v-if="files.length > 0">
          <div v-for="(file, index) in files" :key="index" class="file-item">
            <span class="file-icon">📄</span>
            <span class="file-name">{{ file.name }}</span>
            <button class="btn-remove" @click="removeFile(index)">✕</button>
          </div>
        </transition-group>

        <div class="action-area" v-if="files.length > 0">
          <button @click="processFiles" class="btn-primary" :disabled="status === 'uploading'">
            <span v-if="status === 'uploading'" class="loader"></span>
            {{ status === 'uploading' ? 'Sedang Memproses...' : '🚀 Mulai Proses' }}
          </button>
        </div>

        <transition name="fade">
          <div v-if="status === 'success'" class="result-card">
            <div class="check-icon">✅</div>
            <h3>Selesai!</h3>
            <a :href="downloadUrl" target="_blank" class="btn-download">Download Hasil</a>
            <button @click="resetState" class="btn-text">Ulangi lagi</button>
          </div>
        </transition>

        <div v-if="errorMessage" class="error-msg">⚠️ {{ errorMessage }}</div>
      </main>
    </div>
    
    <footer>
      © 2025 Dimas Aditya Portfolio.
    </footer>
  </div>
</template>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

/* --- RESET & LAYOUT --- */
.main-wrapper {
  font-family: 'Plus Jakarta Sans', sans-serif;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  /* Background lebih soft agar teks lebih pop-up */
  background: #f1f5f9; 
  position: relative;
  overflow: hidden;
  padding: 20px;
  color: #334155; /* Default Text Color (Slate 700) */
}

/* Background Shapes */
.bg-shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(90px);
  z-index: 0;
  animation: float 20s infinite ease-in-out;
}
.shape-1 { width: 400px; height: 400px; background: #a855f7; top: -100px; left: -100px; opacity: 0.25; }
.shape-2 { width: 500px; height: 500px; background: #3b82f6; bottom: -150px; right: -150px; opacity: 0.25; }

@keyframes float {
  0% { transform: translate(0, 0); }
  50% { transform: translate(20px, 40px); }
  100% { transform: translate(0, 0); }
}

/* --- GLASS CARD --- */
.glass-card {
  position: relative;
  z-index: 10;
  /* Background lebih putih agar teks kontras */
  background: rgba(255, 255, 255, 0.7); 
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 20px 50px -12px rgba(0, 0, 0, 0.1);
  border-radius: 24px;
  width: 100%;
  max-width: 550px;
  overflow: hidden;
  transition: transform 0.3s;
}

/* --- HEADER --- */
header {
  text-align: center;
  padding: 40px 30px 20px;
}
.logo { 
  font-size: 1.75rem; 
  font-weight: 800; 
  /* Gradient Text pada Logo */
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.03em;
  margin-bottom: 8px;
}
.subtitle { 
  font-size: 0.95rem; 
  color: #64748b; /* Slate 500 (Soft tapi terbaca) */
  font-weight: 500;
}

/* --- TABS --- */
.tabs {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding: 10px 20px;
  margin: 0 20px;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,0.5);
}
.tabs button {
  flex: 1;
  border: none;
  background: transparent;
  padding: 10px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  color: #64748b; /* Warna teks tab mati */
  transition: all 0.2s;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.tabs button:hover { 
  background: rgba(255,255,255,0.8); 
  color: #334155;
}
.tabs button.active {
  background: white;
  color: #2563eb; /* Biru terang (Royal Blue) */
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  transform: scale(1.02);
}

/* --- CONTENT --- */
.content { padding: 30px; text-align: center; }
h2 { 
  margin: 0 0 8px 0; 
  font-size: 1.5rem; 
  color: #1e293b; /* Slate 800 (Sangat gelap) */
  font-weight: 700;
  letter-spacing: -0.02em;
}
.desc { 
  color: #64748b; 
  font-size: 0.95rem; 
  margin-bottom: 30px; 
  line-height: 1.6; 
}

/* --- UPLOAD ZONE --- */
input[type="file"] { display: none; }
.upload-zone {
  border: 2px dashed #cbd5e1; /* Border lebih soft */
  border-radius: 16px;
  padding: 40px 20px;
  cursor: pointer;
  transition: all 0.3s;
  background: rgba(255,255,255,0.4);
}
.upload-zone:hover, .upload-zone.drag-active {
  border-color: #3b82f6;
  background: rgba(59, 130, 246, 0.05);
}
.upload-zone label { cursor: pointer; display: block; }
.icon-large { font-size: 2.5rem; margin-bottom: 15px; display: block; filter: grayscale(20%); }
.upload-zone p {
  color: #334155;
  font-size: 1rem;
  margin: 0;
}
.upload-zone strong { color: #2563eb; }
.info { 
  display: block; 
  font-size: 0.85rem; 
  color: #94a3b8; /* Slate 400 (Warna keterangan pudar) */
  margin-top: 8px; 
  font-weight: 500;
}

/* --- FILE LIST --- */
.file-list { margin-top: 25px; text-align: left; }
.file-item {
  display: flex;
  align-items: center;
  background: white;
  padding: 12px 16px;
  border-radius: 10px;
  margin-bottom: 10px;
  border: 1px solid #e2e8f0;
  color: #334155;
  font-weight: 500;
}
.file-icon { font-size: 1.2rem; margin-right: 12px; }
.file-name { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 0.95rem; }
.btn-remove {
  background: #fee2e2; border: none; color: #ef4444; 
  width: 28px; height: 28px; border-radius: 6px;
  cursor: pointer; display: flex; align-items: center; justify-content: center;
  transition: 0.2s;
}
.btn-remove:hover { background: #fecaca; }

/* --- BUTTONS --- */
.btn-primary {
  width: 100%;
  /* Gradient lebih modern (Vivid Blue to Indigo) */
  background: linear-gradient(135deg, #3b82f6 0%, #4f46e5 100%);
  color: white;
  border: none;
  padding: 16px;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 25px;
  box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.2);
  transition: all 0.2s;
  display: flex; justify-content: center; align-items: center; gap: 10px;
}
.btn-primary:hover:not(:disabled) { 
  transform: translateY(-2px); 
  box-shadow: 0 10px 15px -3px rgba(79, 70, 229, 0.3); 
}
.btn-primary:disabled { 
  background: #cbd5e1; 
  color: #94a3b8;
  cursor: not-allowed; 
  box-shadow: none; 
}

/* --- RESULT --- */
.result-card {
  margin-top: 30px;
  background: #f0fdf4; /* Hijau sangat muda */
  border: 1px solid #bbf7d0;
  padding: 24px;
  border-radius: 16px;
  text-align: center;
}
.check-icon { font-size: 2.5rem; margin-bottom: 10px; display: block; }
.result-card h3 { color: #166534; margin: 0 0 5px 0; }
.result-card p { color: #15803d; font-size: 0.9rem; margin-bottom: 15px; }

.btn-download {
  display: inline-flex;
  background: #16a34a;
  color: white;
  text-decoration: none;
  padding: 12px 30px;
  border-radius: 50px;
  font-weight: 600;
  box-shadow: 0 4px 10px rgba(22, 163, 74, 0.2);
  transition: 0.2s;
}
.btn-download:hover { background: #15803d; transform: scale(1.05); }

.btn-text { 
  display: block; margin: 15px auto 0;
  background: none; border: none; color: #64748b; 
  text-decoration: underline; cursor: pointer; font-size: 0.85rem; 
}
.btn-text:hover { color: #334155; }

.error-msg { 
  margin-top: 20px; color: #b91c1c; 
  background: #fef2f2; border: 1px solid #fecaca;
  padding: 12px; border-radius: 8px; font-size: 0.9rem; font-weight: 500;
}

footer { margin-top: 40px; font-size: 0.8rem; color: #94a3b8; font-weight: 500; }

/* --- RESPONSIVE --- */
@media (max-width: 480px) {
  .glass-card { border-radius: 0; min-height: 100vh; border: none; background: #fff; }
  .tabs { margin: 0; border-radius: 0; background: #f8fafc; }
  .logo { font-size: 1.5rem; }
  .content { padding: 20px; }
}

/* Loader */
.loader {
  border: 2px solid rgba(255,255,255,0.3);
  border-top: 2px solid white;
  border-radius: 50%; width: 18px; height: 18px;
  animation: spin 1s linear infinite;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

/* Animations */
.list-enter-active, .list-leave-active { transition: all 0.3s ease; }
.list-enter-from, .list-leave-to { opacity: 0; transform: translateY(10px); }
.fade-enter-active { transition: opacity 0.5s ease; }
.fade-enter-from { opacity: 0; }
</style>