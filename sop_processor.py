"""
Modul untuk memproses dokumen SOP (PDF, DOCX, TXT)
"""

import os
from typing import List, Dict, Tuple
import PyPDF2
from docx import Document
from config import SOP_DOCUMENTS_DIR, SUPPORTED_EXTENSIONS, CHUNK_SIZE, CHUNK_OVERLAP


class SOPDocument:
    """Kelas untuk merepresentasikan dokumen SOP"""
    
    def __init__(self, filename: str, content: str, metadata: Dict = None):
        self.filename = filename
        self.content = content
        self.metadata = metadata or {}
        self.chunks = []
    
    def __repr__(self):
        return f"SOPDocument(filename='{self.filename}', content_length={len(self.content)})"


def load_documents() -> List[SOPDocument]:
    """
    Memuat semua dokumen SOP dari direktori SOP_DOCUMENTS_DIR
    
    Returns:
        List[SOPDocument]: Daftar dokumen SOP yang berhasil dimuat
    """
    documents = []
    
    if not os.path.exists(SOP_DOCUMENTS_DIR):
        print(f"Direktori {SOP_DOCUMENTS_DIR} tidak ditemukan. Membuat direktori...")
        os.makedirs(SOP_DOCUMENTS_DIR, exist_ok=True)
        return documents
    
    files = os.listdir(SOP_DOCUMENTS_DIR)
    
    for filename in files:
        file_path = os.path.join(SOP_DOCUMENTS_DIR, filename)
        
        # Skip jika bukan file
        if not os.path.isfile(file_path):
            continue
        
        # Cek ekstensi file
        _, ext = os.path.splitext(filename)
        if ext.lower() not in SUPPORTED_EXTENSIONS:
            print(f"Melewati {filename} (format tidak didukung)")
            continue
        
        try:
            # Ekstrak teks berdasarkan tipe file
            if ext.lower() == '.pdf':
                content = extract_text_from_pdf(file_path)
            elif ext.lower() == '.docx':
                content = extract_text_from_docx(file_path)
            elif ext.lower() == '.txt':
                content = extract_text_from_txt(file_path)
            else:
                continue
            
            if content.strip():
                metadata = {
                    'source': filename,
                    'file_type': ext.lower(),
                    'file_path': file_path
                }
                doc = SOPDocument(filename, content, metadata)
                documents.append(doc)
                print(f"Berhasil memuat: {filename} ({len(content)} karakter)")
            else:
                print(f"{filename} kosong atau tidak dapat dibaca")
                
        except Exception as e:
            print(f"Error memuat {filename}: {str(e)}")
    
    return documents


def extract_text_from_pdf(file_path: str) -> str:
    """
    Ekstrak teks dari file PDF
    
    Args:
        file_path: Path ke file PDF
        
    Returns:
        str: Teks yang diekstrak dari PDF
    """
    text = ""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            num_pages = len(pdf_reader.pages)
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Halaman {page_num + 1} ---\n"
                    text += page_text
    except Exception as e:
        raise Exception(f"Error membaca PDF: {str(e)}")
    
    return text


def extract_text_from_docx(file_path: str) -> str:
    """
    Ekstrak teks dari file DOCX
    
    Args:
        file_path: Path ke file DOCX
        
    Returns:
        str: Teks yang diekstrak dari DOCX
    """
    text = ""
    try:
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        # Ekstrak teks dari tabel juga
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
    except Exception as e:
        raise Exception(f"Error membaca DOCX: {str(e)}")
    
    return text


def extract_text_from_txt(file_path: str) -> str:
    """
    Ekstrak teks dari file TXT
    
    Args:
        file_path: Path ke file TXT
        
    Returns:
        str: Teks yang diekstrak dari TXT
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        return text
    except UnicodeDecodeError:
        # Coba dengan encoding lain jika UTF-8 gagal
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
            return text
        except Exception as e:
            raise Exception(f"Error membaca TXT: {str(e)}")


def chunk_document(document: SOPDocument) -> List[Dict]:
    """
    Memecah dokumen menjadi chunk-chunk kecil untuk embedding
    
    Args:
        document: SOPDocument yang akan dipecah
        
    Returns:
        List[Dict]: Daftar chunk dengan metadata
    """
    chunks = []
    text = document.content
    
    # Pecah berdasarkan ukuran karakter dengan overlap
    start = 0
    chunk_id = 0
    
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk_text = text[start:end]
        
        # Coba untuk memotong di akhir kalimat jika memungkinkan
        if end < len(text):
            # Cari titik terakhir dalam chunk
            last_period = chunk_text.rfind('.')
            last_newline = chunk_text.rfind('\n')
            
            # Gunakan yang lebih akhir antara titik atau newline
            split_point = max(last_period, last_newline)
            
            if split_point > CHUNK_SIZE * 0.5:  # Pastikan tidak terlalu pendek
                chunk_text = chunk_text[:split_point + 1]
                end = start + split_point + 1
        
        chunk = {
            'text': chunk_text.strip(),
            'metadata': {
                'source': document.filename,
                'chunk_id': chunk_id,
                'file_type': document.metadata.get('file_type', 'unknown')
            }
        }
        
        chunks.append(chunk)
        chunk_id += 1
        
        # Pindah ke chunk berikutnya dengan overlap
        start = end - CHUNK_OVERLAP
        
        # Hindari infinite loop
        if start >= len(text) - CHUNK_OVERLAP:
            break
    
    document.chunks = chunks
    return chunks


def process_all_documents() -> Tuple[List[SOPDocument], List[Dict]]:
    """
    Memproses semua dokumen: load dan chunk
    
    Returns:
        Tuple[List[SOPDocument], List[Dict]]: Dokumen dan semua chunks
    """
    print("Memuat dokumen SOP...")
    documents = load_documents()
    
    if not documents:
        print("Tidak ada dokumen yang dimuat!")
        return [], []
    
    print(f"\nBerhasil memuat {len(documents)} dokumen")
    print("\nMemecah dokumen menjadi chunks...")
    
    all_chunks = []
    for doc in documents:
        chunks = chunk_document(doc)
        all_chunks.extend(chunks)
        print(f"  - {doc.filename}: {len(chunks)} chunks")
    
    print(f"\nTotal {len(all_chunks)} chunks siap untuk di-embed")
    
    return documents, all_chunks


if __name__ == "__main__":
    # Test modul
    docs, chunks = process_all_documents()
    print(f"\nRingkasan:")
    print(f"  - Dokumen: {len(docs)}")
    print(f"  - Chunks: {len(chunks)}")
    
    if chunks:
        print(f"\nContoh chunk pertama:")
        print(f"  Source: {chunks[0]['metadata']['source']}")
        print(f"  Text preview: {chunks[0]['text'][:200]}...")
