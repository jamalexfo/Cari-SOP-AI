"""
Modul untuk mengelola vector store menggunakan ChromaDB dan Gemini Embeddings
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict
from google import genai
import hashlib
from config import VECTOR_DB_DIR, EMBEDDING_MODEL, TOP_K_RESULTS


class VectorStore:
    """Kelas untuk mengelola vector database"""
    
    def __init__(self, api_key: str):
        """
        Inisialisasi vector store
        
        Args:
            api_key: Google API key untuk Gemini
        """
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
        
        # Inisialisasi ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=VECTOR_DB_DIR,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Nama collection
        self.collection_name = "sop_documents"
        
        # Buat atau ambil collection
        try:
            self.collection = self.chroma_client.get_collection(
                name=self.collection_name
            )
            print(f"✅ Collection '{self.collection_name}' ditemukan")
        except:
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "SOP Documents Vector Store"}
            )
            print(f"✅ Collection '{self.collection_name}' dibuat")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding untuk teks menggunakan Gemini
        
        Args:
            text: Teks yang akan di-embed
            
        Returns:
            List[float]: Vector embedding
        """
        try:
            result = self.client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=text
            )
            return result.embeddings[0].values
        except Exception as e:
            print(f"❌ Error generating embedding: {str(e)}")
            raise
    
    def add_documents(self, chunks: List[Dict], batch_size: int = 100):
        """
        Menambahkan dokumen ke vector store
        
        Args:
            chunks: List of document chunks dengan metadata
            batch_size: Ukuran batch untuk processing
        """
        if not chunks:
            print("⚠️ Tidak ada chunks untuk ditambahkan")
            return
        
        print(f"\n🔄 Menambahkan {len(chunks)} chunks ke vector store...")
        
        # Process dalam batch
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            
            ids = []
            embeddings = []
            documents = []
            metadatas = []
            
            for chunk in batch:
                # Generate unique ID untuk chunk
                chunk_id = self._generate_chunk_id(chunk)
                ids.append(chunk_id)
                
                # Generate embedding
                try:
                    embedding = self.generate_embedding(chunk['text'])
                    embeddings.append(embedding)
                    documents.append(chunk['text'])
                    metadatas.append(chunk['metadata'])
                except Exception as e:
                    print(f"⚠️ Skipping chunk due to error: {str(e)}")
                    continue
            
            # Tambahkan ke collection
            if ids:
                try:
                    self.collection.add(
                        ids=ids,
                        embeddings=embeddings,
                        documents=documents,
                        metadatas=metadatas
                    )
                    print(f"  ✅ Batch {i//batch_size + 1}: {len(ids)} chunks ditambahkan")
                except Exception as e:
                    print(f"  ❌ Error adding batch: {str(e)}")
        
        print(f"\n✅ Selesai menambahkan dokumen ke vector store")
        print(f"📊 Total items dalam collection: {self.collection.count()}")
    
    def search_similar(self, query: str, top_k: int = TOP_K_RESULTS) -> List[Dict]:
        """
        Mencari dokumen yang mirip dengan query
        
        Args:
            query: Query pencarian
            top_k: Jumlah hasil yang dikembalikan
            
        Returns:
            List[Dict]: Hasil pencarian dengan dokumen dan metadata
        """
        try:
            # Generate embedding untuk query
            query_embedding = self.generate_embedding(query)
            
            # Cari di collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count())
            )
            
            # Format hasil
            formatted_results = []
            
            if results['documents'] and results['documents'][0]:
                for i in range(len(results['documents'][0])):
                    result = {
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    }
                    formatted_results.append(result)
            
            return formatted_results
            
        except Exception as e:
            print(f"❌ Error searching: {str(e)}")
            return []
    
    def clear_collection(self):
        """Menghapus semua data dari collection"""
        try:
            self.chroma_client.delete_collection(name=self.collection_name)
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "SOP Documents Vector Store"}
            )
            print("✅ Collection berhasil di-reset")
        except Exception as e:
            print(f"❌ Error clearing collection: {str(e)}")
    
    def get_stats(self) -> Dict:
        """
        Mendapatkan statistik vector store
        
        Returns:
            Dict: Statistik collection
        """
        return {
            'total_documents': self.collection.count(),
            'collection_name': self.collection_name
        }
    
    def _generate_chunk_id(self, chunk: Dict) -> str:
        """
        Generate unique ID untuk chunk
        
        Args:
            chunk: Chunk data
            
        Returns:
            str: Unique ID
        """
        # Kombinasi source dan chunk_id untuk membuat unique ID
        source = chunk['metadata'].get('source', 'unknown')
        chunk_id = chunk['metadata'].get('chunk_id', 0)
        
        # Buat hash dari text untuk memastikan uniqueness
        text_hash = hashlib.md5(chunk['text'].encode()).hexdigest()[:8]
        
        return f"{source}_{chunk_id}_{text_hash}"


def initialize_vector_store(api_key: str, chunks: List[Dict] = None, force_rebuild: bool = False) -> VectorStore:
    """
    Inisialisasi vector store dan populate dengan dokumen jika perlu
    
    Args:
        api_key: Google API key
        chunks: Document chunks untuk ditambahkan
        force_rebuild: Jika True, rebuild vector store dari awal
        
    Returns:
        VectorStore: Instance vector store
    """
    vector_store = VectorStore(api_key)
    
    # Cek apakah perlu rebuild
    current_count = vector_store.collection.count()
    
    if force_rebuild and current_count > 0:
        print("🔄 Force rebuild: Menghapus data lama...")
        vector_store.clear_collection()
        current_count = 0
    
    # Tambahkan chunks jika ada dan collection kosong
    if chunks and (current_count == 0 or force_rebuild):
        vector_store.add_documents(chunks)
    elif current_count > 0:
        print(f"ℹ️ Vector store sudah berisi {current_count} dokumen")
    
    return vector_store


if __name__ == "__main__":
    # Test modul
    import os
    from sop_processor import process_all_documents
    
    # Ambil API key dari environment variable untuk testing
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("⚠️ Set GOOGLE_API_KEY environment variable untuk testing")
    else:
        # Process documents
        docs, chunks = process_all_documents()
        
        if chunks:
            # Initialize vector store
            vs = initialize_vector_store(api_key, chunks, force_rebuild=True)
            
            # Test search
            print("\n🔍 Testing search...")
            query = "cara menggunakan sistem"
            results = vs.search_similar(query, top_k=3)
            
            print(f"\nHasil pencarian untuk: '{query}'")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. Source: {result['metadata']['source']}")
                print(f"   Text: {result['text'][:200]}...")
