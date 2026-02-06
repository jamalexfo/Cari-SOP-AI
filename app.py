import streamlit as st
from google import genai
import os
from sop_processor import process_all_documents
from vector_store import initialize_vector_store
from config import SOP_DOCUMENTS_DIR, GENERATION_MODEL, TOP_K_RESULTS, USE_GOOGLE_DRIVE, GOOGLE_DRIVE_FOLDER_ID
from drive_sync import create_drive_client


# --- KONFIGURASI APLIKASI ---
st.set_page_config(
    page_title="AI SOP Assistant", 
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI SOP Assistant")
st.caption("Sistem pencarian dan chat SOP menggunakan Gemini AI dengan RAG (Retrieval-Augmented Generation)")

# --- KONFIGURASI GEMINI & GROQ ---
try:
    # Gemini Configuration for Embeddings
    GOOGLE_API_KEY = st.secrets["gemini"]["GOOGLE_API_KEY"]
    gemini_client = genai.Client(api_key=GOOGLE_API_KEY)
    
    # Groq Configuration for Chat Generation
    from groq import Groq
    try:
        if "groq" in st.secrets and "GROQ_API_KEY" in st.secrets["groq"]:
            GROQ_API_KEY = st.secrets["groq"]["GROQ_API_KEY"]
            groq_client = Groq(api_key=GROQ_API_KEY)
            using_groq = True
        else:
            using_groq = False
    except KeyError:
        using_groq = False
        
except KeyError:
    st.error("GOOGLE_API_KEY tidak ditemukan. Pastikan sudah ada di `.streamlit/secrets.toml`")
    st.stop()
except Exception as e:
    st.error(f"Error konfigurasi: {e}")
    st.stop()

# --- INISIALISASI SESSION STATE ---
if 'vector_store' not in st.session_state:
    st.session_state.vector_store = None
if 'documents_loaded' not in st.session_state:
    st.session_state.documents_loaded = False
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'num_documents' not in st.session_state:
    st.session_state.num_documents = 0
if 'num_chunks' not in st.session_state:
    st.session_state.num_chunks = 0

# --- SIDEBAR: MANAJEMEN DOKUMEN ---
with st.sidebar:
    st.header("⚙️ Pengaturan")
    
    st.subheader("📁 Dokumen SOP")
    
    # Google Drive Integration
    if USE_GOOGLE_DRIVE:
        st.info("🔗 Mode: Google Drive Sync")
        
        # Cek apakah Google Drive credentials tersedia
        drive_credentials_available = False
        try:
            if "google_drive" in st.secrets:
                drive_credentials_available = True
        except:
            pass
        
        if not drive_credentials_available:
            st.warning("⚠️ Google Drive credentials belum dikonfigurasi")
            st.caption("Setup credentials di `.streamlit/secrets.toml`")
        
        # Tombol Sync dari Google Drive
        if st.button("🔄 Sync dari Google Drive", use_container_width=True, disabled=not drive_credentials_available):
            with st.spinner("Syncing dari Google Drive..."):
                try:
                    # Ambil credentials dari secrets
                    drive_creds = dict(st.secrets["google_drive"])
                    
                    # Buat Drive client
                    drive_client = create_drive_client(drive_creds, GOOGLE_DRIVE_FOLDER_ID)
                    
                    if drive_client:
                        # Sync folder
                        stats = drive_client.sync_folder(force_download=False)
                        
                        st.success(f"✅ Sync selesai!")
                        st.info(f"Downloaded: {stats['downloaded']} | Skipped: {stats['skipped']} | Failed: {stats['failed']}")
                        
                        # Auto-load documents setelah sync
                        if stats['downloaded'] > 0 or stats['skipped'] > 0:
                            with st.spinner("Memproses dokumen..."):
                                docs, chunks = process_all_documents()
                                
                                if chunks:
                                    st.session_state.vector_store = initialize_vector_store(
                                        GOOGLE_API_KEY, 
                                        chunks, 
                                        force_rebuild=True
                                    )
                                    st.session_state.documents_loaded = True
                                    st.session_state.num_documents = len(docs)
                                    st.session_state.num_chunks = len(chunks)
                                    st.success(f"✅ Berhasil memuat {len(docs)} dokumen")
                                    st.rerun()
                    else:
                        st.error("Gagal membuat Google Drive client")
                        
                except Exception as e:
                    st.error(f"Error sync: {str(e)}")
        
        st.divider()
    else:
        st.info(f"📂 Mode: Local Files\n\nLetakkan file SOP di:\n`{SOP_DOCUMENTS_DIR}`")
    
    # Tombol untuk load/reload dokumen
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Muat Dokumen", use_container_width=True):
            with st.spinner("Memproses dokumen..."):
                try:
                    # Process documents
                    docs, chunks = process_all_documents()
                    
                    if not chunks:
                        st.error("Tidak ada dokumen yang ditemukan!")
                        if not USE_GOOGLE_DRIVE:
                            st.info(f"Pastikan ada file PDF/DOCX/TXT di folder `{SOP_DOCUMENTS_DIR}`")
                        else:
                            st.info("Klik 'Sync dari Google Drive' terlebih dahulu")
                    else:
                        # Initialize vector store
                        st.session_state.vector_store = initialize_vector_store(
                            GOOGLE_API_KEY, 
                            chunks, 
                            force_rebuild=True
                        )
                        st.session_state.documents_loaded = True
                        st.session_state.num_documents = len(docs)
                        st.session_state.num_chunks = len(chunks)
                        st.success(f"✅ Berhasil memuat {len(docs)} dokumen ({len(chunks)} chunks)")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with col2:
        if st.button("🗑️ Reset", use_container_width=True):
            if st.session_state.vector_store:
                st.session_state.vector_store.clear_collection()
            st.session_state.documents_loaded = False
            st.session_state.chat_history = []
            st.session_state.num_documents = 0
            st.session_state.num_chunks = 0
            st.success("✅ Data direset")
            st.rerun()
    
    # Status dokumen
    if st.session_state.documents_loaded:
        st.success("✅ Dokumen siap")
        st.metric("Jumlah Dokumen", st.session_state.num_documents)
        st.metric("Jumlah Chunks", st.session_state.num_chunks)
    else:
        st.warning("⚠️ Belum ada dokumen dimuat")
    
    st.divider()
    
    # Pengaturan pencarian
    st.subheader("🔍 Pengaturan Pencarian")
    top_k = st.slider(
        "Jumlah hasil pencarian",
        min_value=1,
        max_value=10,
        value=TOP_K_RESULTS,
        help="Jumlah chunk dokumen yang akan digunakan sebagai konteks"
    )
    
    st.divider()
    
    # Clear chat history
    if st.button("🧹 Hapus Riwayat Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.success("✅ Riwayat chat dihapus")
        st.rerun()

# --- MAIN CONTENT ---

# Cek apakah dokumen sudah dimuat
if not st.session_state.documents_loaded:
    st.warning("⚠️ Silakan muat dokumen SOP terlebih dahulu menggunakan tombol di sidebar.")
    
    # Instruksi
    st.markdown("""
    ### 📖 Cara Menggunakan:
    
    1. **Siapkan Dokumen SOP**
       - Letakkan file SOP Anda (PDF, DOCX, atau TXT) di folder `sop_documents`
       - Pastikan file dapat dibaca dan tidak terenkripsi
    
    2. **Muat Dokumen**
       - Klik tombol "🔄 Muat Dokumen" di sidebar
       - Tunggu hingga proses selesai
    
    3. **Mulai Bertanya**
       - Ketik pertanyaan Anda tentang SOP
       - AI akan mencari informasi yang relevan dan memberikan jawaban
    
    ### 💡 Tips:
    - Gunakan pertanyaan yang spesifik untuk hasil yang lebih akurat
    - Anda dapat bertanya tentang prosedur, kebijakan, atau informasi lain yang ada di SOP
    - Sistem akan menunjukkan sumber dokumen untuk setiap jawaban
    """)
    
    st.stop()

# Tab untuk berbagai fungsi
tab1, tab2 = st.tabs(["💬 Chat", "📄 Dokumen"])

with tab1:
    st.subheader("💬 Chat dengan AI SOP")
    
    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Tampilkan sumber jika ada
            if "sources" in message and message["sources"]:
                with st.expander("📚 Sumber Informasi"):
                    for i, source in enumerate(message["sources"], 1):
                        st.markdown(f"**{i}. {source['source']}** (Chunk #{source['chunk_id']})")
                        st.text(source['text'][:300] + "..." if len(source['text']) > 300 else source['text'])
                        st.divider()
    
    # Chat input
    user_query = st.chat_input("Tanyakan tentang SOP...")
    
    if user_query:
        # Tambahkan user message ke history
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_query
        })
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_query)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🔍 Mencari informasi di SOP..."):
                try:
                    # Search for relevant documents
                    search_results = st.session_state.vector_store.search_similar(
                        user_query, 
                        top_k=top_k
                    )
                    
                    if not search_results:
                        response_text = "Maaf, saya tidak menemukan informasi yang relevan di dokumen SOP."
                        sources = []
                    else:
                        # Build context from search results
                        context = "\n\n".join([
                            f"[Dokumen: {result['metadata']['source']}, Chunk #{result['metadata']['chunk_id']}]\n{result['text']}"
                            for result in search_results
                        ])
                        
                        # Create prompt
                        prompt = f"""Anda adalah asisten AI yang membantu menjawab pertanyaan tentang SOP (Standard Operating Procedure).

Gunakan HANYA informasi dari konteks dokumen SOP di bawah ini untuk menjawab pertanyaan. Jika informasi tidak ada di konteks, katakan bahwa Anda tidak menemukan informasi tersebut.

KONTEKS DOKUMEN SOP:
{context}

PERTANYAAN:
{user_query}

INSTRUKSI:
1. Jawab pertanyaan berdasarkan konteks di atas
2. Sebutkan dokumen sumber jika relevan
3. Jika ada langkah-langkah, tampilkan dalam format yang terstruktur
4. Jika informasi tidak lengkap, katakan apa yang Anda temukan dan apa yang tidak ada
5. Gunakan bahasa Indonesia yang jelas dan profesional

JAWABAN:"""
                        
                        # Generate response
                        import time
                        import re
                        from config import GROQ_MODEL, GENERATION_MODEL
                        
                        max_retries = 3
                        base_delay = 2
                        
                        response_text = ""
                        
                        # PRIORITY 1: Try Groq (Llama 3)
                        if using_groq:
                            try:
                                chat_completion = groq_client.chat.completions.create(
                                    messages=[
                                        {
                                            "role": "user",
                                            "content": prompt,
                                        }
                                    ],
                                    model=GROQ_MODEL,
                                    temperature=0.7,
                                    max_tokens=4096,
                                )
                                response_text = chat_completion.choices[0].message.content
                            except Exception as e:
                                st.warning(f"⚠️ Groq Error: {e}. Falling back to Gemini...")
                                using_groq = False # Fallback to Gemini
                        
                        # PRIORITY 2: Fallback to Gemini
                        if not response_text:
                            for attempt in range(max_retries):
                                try:
                                    response = gemini_client.models.generate_content(
                                        model=GENERATION_MODEL,
                                        contents=prompt
                                    )
                                    response_text = response.text
                                    break  # Success
                                except Exception as e:
                                    error_str = str(e)
                                    if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                                        if attempt < max_retries - 1:
                                            wait_time = base_delay * (2 ** attempt)
                                            retry_match = re.search(r"retry in (\d+(\.\d+)?)s", error_str)
                                            if not retry_match:
                                                retry_match = re.search(r"retryDelay': '(\d+)s'", error_str)
                                            if retry_match:
                                                wait_time = float(retry_match.group(1)) + 1.0
                                            
                                            st.warning(f"Gemini Rate Limit. Waiting {wait_time:.1f}s...")
                                            time.sleep(wait_time)
                                        else:
                                            st.error(f"❌ Gagal generate jawaban (Rate Limit): {e}")
                                            response_text = "Maaf, sistem sedang sibuk (Rate Limit). Silakan coba lagi nanti."
                                    else:
                                        st.error(f"❌ Error: {e}")
                                        response_text = f"Error: {e}"
                                        break
                        
                        # Extract sources
                        sources = [
                            {
                                'source': result['metadata']['source'],
                                'chunk_id': result['metadata']['chunk_id'],
                                'text': result['text']
                            }
                            for result in search_results
                        ]
                    
                    # Display response
                    st.markdown(response_text)
                    
                    # Display sources
                    if sources:
                        with st.expander("📚 Sumber Informasi"):
                            for i, source in enumerate(sources, 1):
                                st.markdown(f"**{i}. {source['source']}** (Chunk #{source['chunk_id']})")
                                st.text(source['text'][:300] + "..." if len(source['text']) > 300 else source['text'])
                                st.divider()
                    
                    # Add to chat history
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response_text,
                        "sources": sources
                    })
                    
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": error_msg
                    })

with tab2:
    st.subheader("📄 Daftar Dokumen SOP")
    
    if st.session_state.vector_store:
        stats = st.session_state.vector_store.get_stats()
        
        st.info(f"Total chunks dalam database: {stats['total_documents']}")
        
        # List files in SOP directory
        if os.path.exists(SOP_DOCUMENTS_DIR):
            files = [f for f in os.listdir(SOP_DOCUMENTS_DIR) if os.path.isfile(os.path.join(SOP_DOCUMENTS_DIR, f))]
            
            if files:
                st.markdown("### File yang tersedia:")
                for i, file in enumerate(files, 1):
                    file_path = os.path.join(SOP_DOCUMENTS_DIR, file)
                    file_size = os.path.getsize(file_path)
                    file_size_kb = file_size / 1024
                    
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**{i}. {file}**")
                    with col2:
                        st.text(f"{file_size_kb:.2f} KB")
            else:
                st.warning("Tidak ada file di folder SOP")
        else:
            st.error(f"Folder {SOP_DOCUMENTS_DIR} tidak ditemukan")
    else:
        st.warning("Vector store belum diinisialisasi")

# Footer
st.divider()
st.caption("Powered by Gemini AI | RAG System for SOP Documents")