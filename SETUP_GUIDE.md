# 🚀 Quick Setup Guide - AI SOP Assistant

Panduan cepat untuk setup dan menjalankan aplikasi AI SOP Assistant.

## 📋 Checklist Setup

### ✅ Step 1: Install Dependencies (5 menit)

```bash
cd "d:\Project Luar\Edubia\AI-SOP"
pip install -r requirements.txt
```

**Verify:**
```bash
python -c "import streamlit; import chromadb; from google.oauth2 import service_account; print('All dependencies OK!')"
```

---

### ✅ Step 2: Setup Gemini API Key (2 menit)

1. **Dapatkan API Key:**
   - Buka: https://aistudio.google.com/app/apikey
   - Login dengan Google account
   - Klik "Create API Key"
   - Copy API key

2. **Buat file secrets:**
   ```bash
   mkdir .streamlit
   notepad .streamlit\secrets.toml
   ```

3. **Paste ke secrets.toml:**
   ```toml
   [gemini]
   GOOGLE_API_KEY = "paste-api-key-anda-disini"
   ```

4. **Save dan close**

---

### ✅ Step 3: Setup Google Drive (30-45 menit)

#### 3.1. Create Google Cloud Project

1. Buka: https://console.cloud.google.com
2. Klik dropdown project (atas) → "New Project"
3. Project name: `ai-sop-assistant`
4. Klik "Create"
5. Tunggu project dibuat (~30 detik)

#### 3.2. Enable Google Drive API

1. Pastikan project `ai-sop-assistant` terpilih
2. Menu (☰) → "APIs & Services" → "Library"
3. Search: `Google Drive API`
4. Klik "Google Drive API"
5. Klik "Enable"
6. Tunggu (~10 detik)

#### 3.3. Create Service Account

1. Menu (☰) → "APIs & Services" → "Credentials"
2. Klik "Create Credentials" → "Service Account"
3. Fill form:
   - **Service account name**: `sop-reader`
   - **Service account ID**: (auto-filled)
   - **Description**: `Read SOP files from Google Drive`
4. Klik "Create and Continue"
5. **Grant role**: Skip (klik "Continue")
6. **Grant users access**: Skip (klik "Done")

#### 3.4. Create & Download Key

1. Di halaman Credentials, klik service account `sop-reader@...`
2. Tab "Keys" → "Add Key" → "Create new key"
3. Pilih "JSON"
4. Klik "Create"
5. File JSON otomatis download
6. **Simpan file ini dengan aman!**

#### 3.5. Share Google Drive Folder

1. **Buka file JSON** yang baru didownload
2. **Copy email** dari field `client_email`
   - Contoh: `sop-reader@ai-sop-assistant.iam.gserviceaccount.com`
3. **Buka Google Drive folder SOP:**
   - https://drive.google.com/drive/folders/144PlGFVTs6VUM6q-QEZ0oFRn03jHfOW15XO-RmCebDzTys_w4o8zyQilCkctw2WbWdyG9SWs
4. **Klik "Share"** (icon orang dengan +)
5. **Paste email** service account
6. **Set permission**: "Viewer"
7. **UNCHECK** "Notify people"
8. **Klik "Share"**

#### 3.6. Configure Secrets

1. **Buka file JSON** credentials
2. **Edit `.streamlit/secrets.toml`**:
   ```bash
   notepad .streamlit\secrets.toml
   ```

3. **Tambahkan section `[google_drive]`:**
   ```toml
   [gemini]
   GOOGLE_API_KEY = "your-existing-key"

   [google_drive]
   type = "service_account"
   project_id = "COPY-dari-JSON"
   private_key_id = "COPY-dari-JSON"
   private_key = "COPY-dari-JSON-HATI-HATI"
   client_email = "COPY-dari-JSON"
   client_id = "COPY-dari-JSON"
   auth_uri = "https://accounts.google.com/o/oauth2/auth"
   token_uri = "https://oauth2.googleapis.com/token"
   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
   client_x509_cert_url = "COPY-dari-JSON"
   universe_domain = "googleapis.com"
   ```

   **⚠️ PENTING untuk `private_key`:**
   - Format harus: `"-----BEGIN PRIVATE KEY-----\nKEY-CONTENT\n-----END PRIVATE KEY-----\n"`
   - Pastikan ada `\n` di awal, tengah, dan akhir
   - Jangan ubah atau hapus `\n`

4. **Save file**

---

### ✅ Step 4: Test Aplikasi (5 menit)

1. **Jalankan aplikasi:**
   ```bash
   streamlit run app.py
   ```

2. **Browser akan otomatis terbuka**

3. **Test Google Drive Sync:**
   - Lihat sidebar → harus ada "Mode: Google Drive Sync"
   - Klik "🔄 Sync dari Google Drive"
   - Tunggu download selesai
   - Check: "Downloaded: X | Skipped: Y"

4. **Test Chat:**
   - Tunggu dokumen termuat
   - Ketik pertanyaan tentang SOP
   - Verify jawaban muncul dengan sumber

---

## 🐛 Troubleshooting

### Error: "GOOGLE_API_KEY tidak ditemukan"
**Solusi:**
- Check file `.streamlit/secrets.toml` ada
- Check format TOML benar (no typo)
- Restart aplikasi

### Error: "Google Drive credentials belum dikonfigurasi"
**Solusi:**
- Check section `[google_drive]` ada di secrets.toml
- Check semua field terisi
- Check format `private_key` (harus ada `\n`)

### Error: "Permission denied" saat sync
**Solusi:**
- Verify folder sudah di-share dengan service account email
- Check permission: harus "Viewer" atau lebih
- Coba share ulang

### Error: "Invalid private_key"
**Solusi:**
- Copy ulang dari JSON file
- Pastikan format: `"-----BEGIN PRIVATE KEY-----\nKEY\n-----END PRIVATE KEY-----\n"`
- Jangan ada spasi extra
- Semua `\n` harus ada

### Files tidak terdownload
**Solusi:**
- Check internet connection
- Check folder ID di `config.py`
- Check file format (harus PDF, DOCX, TXT)
- Lihat error message di terminal

---

## 📝 Alternative: Development Mode (Tanpa Google Drive)

Jika Anda ingin test tanpa setup Google Drive:

1. **Edit `config.py`:**
   ```python
   USE_GOOGLE_DRIVE = False  # Ubah dari True ke False
   ```

2. **Download files manual:**
   - Download dari Google Drive
   - Letakkan di folder `sop_documents/`

3. **Run aplikasi:**
   ```bash
   streamlit run app.py
   ```

4. **Klik "Muat Dokumen"** (bukan "Sync dari Google Drive")

---

## 🚀 Deploy ke Streamlit Cloud

Setelah test lokal berhasil:

1. **Push ke GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit with Google Drive integration"
   git remote add origin https://github.com/username/ai-sop.git
   git push -u origin main
   ```

2. **Deploy:**
   - Buka: https://share.streamlit.io
   - Login dengan GitHub
   - Klik "New app"
   - Pilih repository
   - Configure secrets (copy dari `.streamlit/secrets.toml`)
   - Deploy!

**Panduan lengkap:** [DEPLOYMENT.md](DEPLOYMENT.md)

---

## ✅ Success Criteria

Aplikasi berhasil jika:
- ✅ Streamlit app terbuka tanpa error
- ✅ Sidebar menampilkan "Mode: Google Drive Sync"
- ✅ Sync berhasil download files
- ✅ Dokumen termuat (lihat jumlah dokumen & chunks)
- ✅ Chat berfungsi dan memberikan jawaban
- ✅ Source citation ditampilkan

---

## 📞 Need Help?

1. Check error message di terminal
2. Lihat troubleshooting section di atas
3. Review [DEPLOYMENT.md](DEPLOYMENT.md) untuk detail lengkap
4. Check logs di Streamlit Cloud (jika sudah deploy)

---

## 🎯 Next Steps

Setelah setup berhasil:

1. ✅ Test dengan berbagai pertanyaan SOP
2. ✅ Verify accuracy jawaban
3. ✅ Deploy ke Streamlit Cloud
4. ✅ Share link dengan team
5. ✅ Monitor usage dan feedback

**Selamat! Aplikasi AI SOP Assistant siap digunakan! 🎉**
