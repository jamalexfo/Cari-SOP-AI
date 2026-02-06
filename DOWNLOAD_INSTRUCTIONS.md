# 📥 Cara Download File SOP dari Google Drive

## Link Google Drive
https://drive.google.com/drive/u/0/folders/144PlGFVTs6VUM6q-QEZ0oFRn03jHfOW15XO-RmCebDzTys_w4o8zyQilCkctw2WbWdyG9SWs

## Langkah-langkah Download

### Metode 1: Download Semua File Sekaligus

1. **Buka link Google Drive** di browser
2. **Klik kanan pada folder** atau area kosong
3. **Pilih "Download"** atau "Unduh"
4. Google Drive akan membuat file ZIP berisi semua file
5. **Extract file ZIP** ke folder `sop_documents` di project ini

### Metode 2: Download File Satu per Satu

1. **Buka link Google Drive** di browser
2. **Klik pada file** yang ingin didownload
3. **Klik tombol Download** (ikon panah ke bawah) di toolbar
4. **Pindahkan file** ke folder `sop_documents`

### Metode 3: Menggunakan Google Drive Desktop

1. **Install Google Drive for Desktop** jika belum ada
2. **Sync folder** tersebut ke komputer Anda
3. **Copy file** dari folder sync ke `sop_documents`

## Setelah Download

1. Pastikan semua file ada di folder `sop_documents`
2. Cek format file (harus PDF, DOCX, atau TXT)
3. Jalankan aplikasi: `streamlit run app.py`
4. Klik "🔄 Muat Dokumen" di sidebar
5. Tunggu proses selesai
6. Mulai bertanya tentang SOP!

## Troubleshooting

### File tidak bisa didownload
- Pastikan Anda memiliki akses ke folder Google Drive
- Login dengan akun yang memiliki permission
- Coba gunakan browser lain (Chrome/Firefox)

### File terenkripsi atau tidak bisa dibaca
- Pastikan file tidak ter-password
- Cek apakah file corrupt
- Coba buka file manual untuk memastikan bisa dibaca

### Folder `sop_documents` tidak ada
- Folder akan dibuat otomatis saat aplikasi dijalankan
- Atau buat manual: `mkdir sop_documents`
