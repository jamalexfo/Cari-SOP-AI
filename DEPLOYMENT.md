# 🚀 Deployment Guide - Streamlit Cloud

Panduan lengkap untuk deploy AI SOP Assistant ke Streamlit Community Cloud dengan Google Drive integration.

## 📋 Prerequisites

1. **Akun Google Cloud Platform** (gratis)
2. **Akun GitHub** (gratis)
3. **Akun Streamlit Community Cloud** (gratis)
4. **Akses ke folder Google Drive** yang berisi file SOP

---

## 🔧 Part 1: Setup Google Cloud & Drive API

### Step 1: Create Google Cloud Project

1. Buka [Google Cloud Console](https://console.cloud.google.com)
2. Klik **"Select a project"** → **"New Project"**
3. Nama project: `ai-sop-assistant` (atau nama lain)
4. Klik **"Create"**

### Step 2: Enable Google Drive API

1. Di Google Cloud Console, pilih project Anda
2. Buka menu **"APIs & Services"** → **"Library"**
3. Search: **"Google Drive API"**
4. Klik **"Google Drive API"** → **"Enable"**

### Step 3: Create Service Account

1. Buka **"APIs & Services"** → **"Credentials"**
2. Klik **"Create Credentials"** → **"Service Account"**
3. Isi form:
   - **Service account name**: `sop-drive-reader`
   - **Service account ID**: (auto-generated)
   - **Description**: `Service account untuk membaca file SOP dari Google Drive`
4. Klik **"Create and Continue"**
5. **Grant role**: Pilih **"Basic"** → **"Viewer"** (atau skip)
6. Klik **"Continue"** → **"Done"**

### Step 4: Create & Download JSON Key

1. Di halaman **"Credentials"**, klik service account yang baru dibuat
2. Tab **"Keys"** → **"Add Key"** → **"Create new key"**
3. Pilih **"JSON"** → **"Create"**
4. File JSON akan otomatis terdownload
5. **SIMPAN FILE INI DENGAN AMAN** - jangan share ke siapapun!

### Step 5: Share Google Drive Folder

1. Buka file JSON yang didownload
2. Copy email dari field `client_email` (contoh: `sop-drive-reader@ai-sop-assistant.iam.gserviceaccount.com`)
3. Buka [Google Drive folder SOP Anda](https://drive.google.com/drive/u/0/folders/144PlGFVTs6VUM6q-QEZ0oFRn03jHfOW15XO-RmCebDzTys_w4o8zyQilCkctw2WbWdyG9SWs)
4. Klik **"Share"** (icon orang dengan +)
5. Paste email service account
6. Set permission: **"Viewer"**
7. **UNCHECK** "Notify people" (karena ini bukan email orang)
8. Klik **"Share"**

✅ **Google Cloud setup selesai!**

---

## 📦 Part 2: Prepare Code for Deployment

### Step 1: Update .gitignore

Pastikan file `.gitignore` sudah benar:

```gitignore
# Streamlit secrets (JANGAN COMMIT!)
.streamlit/secrets.toml

# SOP Documents
sop_documents/
*.pdf
*.docx

# Vector Database
vector_db/

# Python
__pycache__/
*.pyc
```

### Step 2: Create secrets.toml (Local Testing)

1. Copy template:
   ```bash
   copy .streamlit\secrets.toml.example .streamlit\secrets.toml
   ```

2. Buka file JSON credentials yang didownload dari Google Cloud

3. Edit `.streamlit/secrets.toml`:
   ```toml
   [gemini]
   GOOGLE_API_KEY = "your-gemini-api-key"
   
   [google_drive]
   type = "service_account"
   project_id = "paste-dari-json"
   private_key_id = "paste-dari-json"
   private_key = "paste-dari-json-HATI-HATI-dengan-newline"
   client_email = "paste-dari-json"
   client_id = "paste-dari-json"
   auth_uri = "https://accounts.google.com/o/oauth2/auth"
   token_uri = "https://oauth2.googleapis.com/token"
   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
   client_x509_cert_url = "paste-dari-json"
   universe_domain = "googleapis.com"
   ```

   **PENTING untuk `private_key`:**
   - Harus dalam format: `"-----BEGIN PRIVATE KEY-----\nKEY-CONTENT\n-----END PRIVATE KEY-----\n"`
   - Pastikan ada `\n` (newline) di awal dan akhir
   - Jangan hapus `\n` di tengah key

### Step 3: Test Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

Test:
1. Klik **"Sync dari Google Drive"**
2. Pastikan file terdownload
3. Klik **"Muat Dokumen"**
4. Test chat

---

## ☁️ Part 3: Deploy to Streamlit Cloud

### Step 1: Push to GitHub

```bash
# Initialize git (jika belum)
git init

# Add files
git add .

# Commit
git commit -m "Add Google Drive integration"

# Create repo di GitHub dan push
git remote add origin https://github.com/username/ai-sop.git
git branch -M main
git push -u origin main
```

### Step 2: Connect to Streamlit Cloud

1. Buka [share.streamlit.io](https://share.streamlit.io)
2. Login dengan GitHub
3. Klik **"New app"**
4. Pilih:
   - **Repository**: `username/ai-sop`
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. Klik **"Advanced settings"**

### Step 3: Configure Secrets

Di **"Secrets"** section, paste isi dari `.streamlit/secrets.toml`:

```toml
[gemini]
GOOGLE_API_KEY = "your-gemini-api-key"

[google_drive]
type = "service_account"
project_id = "your-project-id"
private_key_id = "your-private-key-id"
private_key = "-----BEGIN PRIVATE KEY-----\nYOUR-KEY\n-----END PRIVATE KEY-----\n"
client_email = "your-service-account@project.iam.gserviceaccount.com"
client_id = "your-client-id"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "your-cert-url"
universe_domain = "googleapis.com"
```

### Step 4: Deploy!

1. Klik **"Deploy!"**
2. Tunggu proses deployment (2-5 menit)
3. Aplikasi akan tersedia di: `https://username-ai-sop-xxx.streamlit.app`

---

## ✅ Part 4: Verify Deployment

1. **Buka aplikasi** di browser
2. **Check sidebar** - harus ada "Mode: Google Drive Sync"
3. **Klik "Sync dari Google Drive"**
4. **Verify** file terdownload dan dokumen termuat
5. **Test chat** dengan pertanyaan tentang SOP

---

## 🔄 Update File SOP

### Menambah File Baru:

1. Upload file baru ke Google Drive folder
2. Buka aplikasi Streamlit
3. Klik **"Sync dari Google Drive"**
4. File baru otomatis terdownload dan diproses

### Menghapus File:

1. Hapus file dari Google Drive folder
2. Di aplikasi, klik **"Reset"** di sidebar
3. Klik **"Sync dari Google Drive"**
4. Database akan rebuild tanpa file yang dihapus

### Update File:

1. Replace file di Google Drive
2. Di aplikasi, klik **"Sync dari Google Drive"** dengan force download
3. Atau: Reset → Sync

---

## 🐛 Troubleshooting

### Error: "Google Drive credentials belum dikonfigurasi"

**Solusi:**
- Pastikan secrets sudah dikonfigurasi di Streamlit Cloud
- Check format TOML (indentasi, quotes)
- Restart aplikasi

### Error: "Permission denied" saat sync

**Solusi:**
- Pastikan folder Google Drive sudah di-share dengan service account email
- Check permission: harus minimal "Viewer"
- Coba share ulang

### Error: "Invalid private_key"

**Solusi:**
- Check format private_key di secrets
- Harus ada `\n` di awal dan akhir
- Pastikan tidak ada spasi extra
- Format: `"-----BEGIN PRIVATE KEY-----\nKEY\n-----END PRIVATE KEY-----\n"`

### File tidak terdownload

**Solusi:**
- Check format file (harus PDF, DOCX, atau TXT)
- Check folder ID di `config.py`
- Check koneksi internet
- Lihat logs di Streamlit Cloud

### Aplikasi crash saat deploy

**Solusi:**
- Check logs di Streamlit Cloud
- Pastikan semua dependencies di `requirements.txt`
- Check Python version compatibility
- Restart aplikasi

---

## 📊 Monitoring

### Check Logs:

1. Buka aplikasi di Streamlit Cloud
2. Klik **"Manage app"** (kanan atas)
3. Tab **"Logs"**
4. Monitor untuk errors

### Check Usage:

- Streamlit Cloud free tier: 1GB RAM, 1 CPU
- Jika aplikasi sering crash, pertimbangkan upgrade

---

## 🔒 Security Best Practices

1. **JANGAN commit** `.streamlit/secrets.toml` ke Git
2. **JANGAN share** service account JSON key
3. **Gunakan** service account dengan permission minimal (Viewer only)
4. **Rotate** credentials secara berkala
5. **Monitor** access logs di Google Cloud Console

---

## 💡 Tips

1. **Development vs Production:**
   - Set `USE_GOOGLE_DRIVE = False` di `config.py` untuk development lokal
   - Set `USE_GOOGLE_DRIVE = True` untuk production

2. **Performance:**
   - Limit jumlah file SOP (max ~100 files)
   - Gunakan file yang tidak terlalu besar (max ~10MB per file)
   - ChromaDB akan auto-persist, tidak perlu rebuild setiap kali

3. **Updates:**
   - Push code changes ke GitHub
   - Streamlit Cloud akan auto-redeploy
   - Secrets tidak perlu diupdate kecuali credentials berubah

---

## 📞 Support

Jika ada masalah:

1. Check troubleshooting section di atas
2. Check logs di Streamlit Cloud
3. Verify Google Cloud setup
4. Test locally terlebih dahulu

---

## 🎉 Selamat!

Aplikasi AI SOP Assistant Anda sekarang live di cloud dan bisa diakses dari mana saja! 🚀
