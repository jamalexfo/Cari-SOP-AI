# 📚 AI SOP Assistant

Aplikasi web interaktif yang dibangun menggunakan **Streamlit** dan **Gemini AI** untuk mencari dan bertanya tentang dokumen SOP (Standard Operating Procedure). Sistem ini menggunakan **RAG (Retrieval-Augmented Generation)** untuk memberikan jawaban yang akurat berdasarkan dokumen SOP yang tersedia.

## ✨ Fitur Utama

* **Retrieval-Augmented Generation (RAG):** Menggunakan Gemini AI untuk menjawab pertanyaan berdasarkan konteks dokumen SOP
* **Google Drive Integration:** Otomatis sync file SOP dari Google Drive
* **Multi-Format Support:** Mendukung file PDF, DOCX, dan TXT
* **Semantic Search:** Pencarian cerdas menggunakan vector embeddings
* **Chat Interface:** Interface chat yang intuitif dengan riwayat percakapan
* **Source Citation:** Setiap jawaban dilengkapi dengan sumber dokumen
* **Vector Database:** Menggunakan ChromaDB untuk penyimpanan dan pencarian efisien
* **Cloud Ready:** Siap deploy ke Streamlit Community Cloud

## 🚀 Quick Start

### 1. Instalasi Dependencies

```bash
pip install -r requirements.txt
```

### 2. Konfigurasi API Keys

Buat file `.streamlit/secrets.toml`:

```toml
[gemini]
GOOGLE_API_KEY = "your-google-api-key-here"

[google_drive]
type = "service_account"
project_id = "your-project-id"
# ... (lihat .streamlit/secrets.toml.example untuk template lengkap)
```

**Dapatkan API Keys:**
- Gemini API: https://aistudio.google.com/app/apikey
- Google Drive: Lihat [DEPLOYMENT.md](DEPLOYMENT.md) untuk setup lengkap

### 3. Setup Google Drive (Opsional - untuk Auto-Sync)

**Untuk development lokal tanpa Google Drive:**
- Set `USE_GOOGLE_DRIVE = False` di `config.py`
- Letakkan file SOP manual di folder `sop_documents/`

**Untuk production dengan Google Drive sync:**
- Ikuti panduan lengkap di [DEPLOYMENT.md](DEPLOYMENT.md)
- Setup Google Cloud Project & Service Account
- Configure credentials di `.streamlit/secrets.toml`

### 4. Jalankan Aplikasi

```bash
streamlit run app.py
```

### 5. Sync & Muat Dokumen

**Jika menggunakan Google Drive:**
1. Klik "🔄 Sync dari Google Drive" di sidebar
2. File otomatis terdownload dari Google Drive
3. Dokumen otomatis termuat

**Jika menggunakan local files:**
1. Letakkan file di folder `sop_documents/`
2. Klik "🔄 Muat Dokumen" di sidebar

## 🏗️ Struktur Project

```
AI-SOP/
├── app.py                          # Aplikasi utama Streamlit
├── config.py                       # Konfigurasi aplikasi
├── sop_processor.py                # Modul pemrosesan dokumen
├── vector_store.py                 # Modul vector database
├── drive_sync.py                   # Modul Google Drive sync
├── requirements.txt                # Dependencies
├── README.md                       # Dokumentasi utama
├── DEPLOYMENT.md                   # Panduan deployment
├── DOWNLOAD_INSTRUCTIONS.md        # Panduan download manual
├── .gitignore                      # Git ignore rules
├── .streamlit/
│   ├── secrets.toml               # API keys (jangan commit!)
│   └── secrets.toml.example       # Template secrets
├── sop_documents/                 # Folder untuk file SOP (auto-created)
└── vector_db/                     # ChromaDB storage (auto-created)
```

## 💡 Tips Penggunaan

1. **Pertanyaan Spesifik:** Gunakan pertanyaan yang spesifik untuk hasil yang lebih akurat
   - ✅ "Bagaimana prosedur pengajuan cuti?"
   - ❌ "Cuti"

2. **Cek Sumber:** Selalu periksa sumber dokumen yang ditampilkan untuk memverifikasi informasi

3. **Update Dokumen:** Jika ada dokumen baru atau perubahan, klik "🔄 Muat Dokumen" untuk refresh database

4. **Reset Database:** Jika ada masalah, gunakan tombol "🗑️ Reset" untuk membersihkan database

## 🔧 Konfigurasi Lanjutan

Edit file `config.py` untuk mengubah:

- `CHUNK_SIZE`: Ukuran chunk dokumen (default: 1000 karakter)
- `CHUNK_OVERLAP`: Overlap antar chunk (default: 200 karakter)
- `TOP_K_RESULTS`: Jumlah hasil pencarian (default: 5)
- `EMBEDDING_MODEL`: Model embedding Gemini
- `GENERATION_MODEL`: Model generasi untuk chat

## 🐛 Troubleshooting

### Error: "Tidak ada dokumen yang ditemukan"
- Pastikan file SOP ada di folder `sop_documents`
- Cek format file (harus PDF, DOCX, atau TXT)

### Error: "GOOGLE_API_KEY tidak ditemukan"
- Pastikan file `.streamlit/secrets.toml` sudah dibuat
- Cek format file sesuai contoh di atas

### Hasil pencarian tidak akurat
- Coba tingkatkan jumlah hasil pencarian di sidebar
- Pastikan dokumen SOP memiliki konten yang jelas
- Gunakan pertanyaan yang lebih spesifik

## 📝 Lisensi

MIT License

## 🤝 Kontribusi

Kontribusi selalu diterima! Silakan buat issue atau pull request.

## 📧 Kontak

Untuk pertanyaan atau dukungan, silakan buat issue di repository ini.