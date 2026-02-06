"""
Modul untuk sinkronisasi file dari Google Drive
"""

import os
import io
from typing import List, Dict, Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from googleapiclient.errors import HttpError
from config import SOP_DOCUMENTS_DIR, SUPPORTED_EXTENSIONS


class GoogleDriveSync:
    """Kelas untuk mengelola sinkronisasi dengan Google Drive"""
    
    def __init__(self, credentials_dict: Dict, folder_id: str):
        """
        Inisialisasi Google Drive client
        
        Args:
            credentials_dict: Dictionary berisi service account credentials
            folder_id: ID folder Google Drive yang akan di-sync
        """
        self.folder_id = folder_id
        self.credentials = None
        self.service = None
        
        try:
            # Create credentials dari dictionary
            SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
            self.credentials = service_account.Credentials.from_service_account_info(
                credentials_dict,
                scopes=SCOPES
            )
            
            # Build Drive service
            self.service = build('drive', 'v3', credentials=self.credentials)
            print("Google Drive client berhasil diinisialisasi")
            
        except Exception as e:
            raise Exception(f"Error inisialisasi Google Drive: {str(e)}")
    
    def list_files_in_folder(self) -> List[Dict]:
        """
        List semua file di folder Google Drive
        
        Returns:
            List[Dict]: List file dengan metadata
        """
        try:
            # Query untuk list file di folder
            query = f"'{self.folder_id}' in parents and trashed=false"
            
            results = self.service.files().list(
                q=query,
                fields="files(id, name, mimeType, modifiedTime, size)",
                pageSize=100
            ).execute()
            
            files = results.get('files', [])
            
            # Filter hanya file yang didukung
            supported_files = []
            for file in files:
                name = file.get('name', '')
                _, ext = os.path.splitext(name)
                
                # Cek ekstensi
                if ext.lower() in SUPPORTED_EXTENSIONS:
                    supported_files.append(file)
                else:
                    print(f"Melewati {name} (format tidak didukung)")
            
            return supported_files
            
        except HttpError as error:
            print(f"Error listing files: {error}")
            return []
        except Exception as e:
            print(f"Error: {str(e)}")
            return []
    
    def download_file(self, file_id: str, file_name: str, destination_path: str) -> bool:
        """
        Download file dari Google Drive
        
        Args:
            file_id: ID file di Google Drive
            file_name: Nama file
            destination_path: Path tujuan download
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        try:
            # Request file
            request = self.service.files().get_media(fileId=file_id)
            
            # Download file
            file_path = os.path.join(destination_path, file_name)
            fh = io.FileIO(file_path, 'wb')
            downloader = MediaIoBaseDownload(fh, request)
            
            done = False
            while not done:
                status, done = downloader.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"  Downloading {file_name}: {progress}%", end='\r')
            
            print(f"  Berhasil download: {file_name}                    ")
            return True
            
        except HttpError as error:
            print(f"  Error downloading {file_name}: {error}")
            return False
        except Exception as e:
            print(f"  Error: {str(e)}")
            return False
    
    def sync_folder(self, force_download: bool = False) -> Dict:
        """
        Sync semua file dari Google Drive ke local folder
        
        Args:
            force_download: Jika True, download ulang semua file
            
        Returns:
            Dict: Statistik sync (downloaded, skipped, failed)
        """
        stats = {
            'downloaded': 0,
            'skipped': 0,
            'failed': 0,
            'total': 0
        }
        
        try:
            # Pastikan destination folder ada
            os.makedirs(SOP_DOCUMENTS_DIR, exist_ok=True)
            
            # List file di Google Drive
            print("Mengambil daftar file dari Google Drive...")
            files = self.list_files_in_folder()
            stats['total'] = len(files)
            
            if not files:
                print("Tidak ada file ditemukan di Google Drive")
                return stats
            
            print(f"\nDitemukan {len(files)} file di Google Drive")
            print("Memulai download...\n")
            
            # Download setiap file
            for file in files:
                file_id = file['id']
                file_name = file['name']
                file_path = os.path.join(SOP_DOCUMENTS_DIR, file_name)
                
                # Cek apakah file sudah ada
                if os.path.exists(file_path) and not force_download:
                    # Bisa ditambahkan pengecekan modified time di sini
                    print(f"  Melewati {file_name} (sudah ada)")
                    stats['skipped'] += 1
                    continue
                
                # Download file
                success = self.download_file(file_id, file_name, SOP_DOCUMENTS_DIR)
                
                if success:
                    stats['downloaded'] += 1
                else:
                    stats['failed'] += 1
            
            print(f"\nSync selesai:")
            print(f"  - Downloaded: {stats['downloaded']}")
            print(f"  - Skipped: {stats['skipped']}")
            print(f"  - Failed: {stats['failed']}")
            print(f"  - Total: {stats['total']}")
            
            return stats
            
        except Exception as e:
            print(f"Error saat sync: {str(e)}")
            return stats
    
    def get_folder_info(self) -> Optional[Dict]:
        """
        Ambil informasi folder Google Drive
        
        Returns:
            Dict: Informasi folder atau None jika error
        """
        try:
            folder = self.service.files().get(
                fileId=self.folder_id,
                fields="id, name, modifiedTime"
            ).execute()
            
            return folder
            
        except HttpError as error:
            print(f"Error getting folder info: {error}")
            return None
        except Exception as e:
            print(f"Error: {str(e)}")
            return None


def create_drive_client(credentials_dict: Dict, folder_id: str) -> Optional[GoogleDriveSync]:
    """
    Helper function untuk membuat Google Drive client
    
    Args:
        credentials_dict: Service account credentials
        folder_id: Google Drive folder ID
        
    Returns:
        GoogleDriveSync instance atau None jika error
    """
    try:
        client = GoogleDriveSync(credentials_dict, folder_id)
        return client
    except Exception as e:
        print(f"Error creating Drive client: {str(e)}")
        return None


if __name__ == "__main__":
    # Test modul (memerlukan credentials)
    import json
    
    print("Test Google Drive Sync Module")
    print("Untuk testing, pastikan Anda sudah setup:")
    print("1. Service account credentials")
    print("2. Share folder dengan service account email")
    print("\nContoh penggunaan:")
    print("""
    # Load credentials dari file JSON
    with open('credentials.json', 'r') as f:
        creds = json.load(f)
    
    # Buat client
    folder_id = "your-folder-id"
    client = create_drive_client(creds, folder_id)
    
    if client:
        # List files
        files = client.list_files_in_folder()
        print(f"Found {len(files)} files")
        
        # Sync folder
        stats = client.sync_folder()
        print(f"Downloaded {stats['downloaded']} files")
    """)
