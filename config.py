"""
Konfigurasi untuk Aplikasi SOP RAG System
"""

import os

# Direktori untuk menyimpan dokumen SOP
SOP_DOCUMENTS_DIR = "sop_documents"

# Direktori untuk menyimpan vector database
VECTOR_DB_DIR = "vector_db"

# Format file yang didukung
SUPPORTED_EXTENSIONS = ['.pdf', '.docx', '.txt']

# Pengaturan untuk chunking dokumen
CHUNK_SIZE = 1000  # Jumlah karakter per chunk
CHUNK_OVERLAP = 200  # Overlap antar chunk untuk konteks

# Model embedding dari Gemini
EMBEDDING_MODEL = "models/gemini-embedding-001"

# Model generasi untuk chat
GENERATION_MODEL = "models/gemini-2.0-flash"  # Deprecated for main chat, used for fallback/embedding
GROQ_MODEL = "llama-3.3-70b-versatile"

# Jumlah dokumen yang akan diambil untuk konteks
TOP_K_RESULTS = 5

# Google Drive Configuration
GOOGLE_DRIVE_FOLDER_ID = "144PlGFVTs6VUM6q-QEZ0oFRn03jHfOW15XO-RmCebDzTys_w4o8zyQilCkctw2WbWdyG9SWs"
USE_GOOGLE_DRIVE = True  # Set False untuk development lokal tanpa Google Drive

# Pastikan direktori ada
os.makedirs(SOP_DOCUMENTS_DIR, exist_ok=True)
os.makedirs(VECTOR_DB_DIR, exist_ok=True)
