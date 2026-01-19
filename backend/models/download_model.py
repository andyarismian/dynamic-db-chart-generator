#!/usr/bin/env python3
"""
Script to download Qwen2.5-1.5B-Instruct model for natural language query understanding
Optimized for Docker execution - Using Qwen2.5 for better multilingual support
"""
import sys
import urllib.request
from pathlib import Path

# Model configuration - Qwen2.5-1.5B-Instruct (excellent for multilingual, including Indonesian)
MODEL = {
    "name": "Qwen2.5-1.5B-Instruct (Q5_K_M)",
    "url": "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q5_k_m.gguf",
    "filename": "qwen2.5-1.5b-instruct-q5_k_m.gguf",
    "size": "~1.1 GB"
}


def download_with_progress(url: str, filepath: str):
    """Download file with progress bar"""
    def reporthook(count, block_size, total_size):
        if total_size > 0:
            percent = min(int(count * block_size * 100 / total_size), 100)
            downloaded_gb = count * block_size / (1024**3)
            total_gb = total_size / (1024**3)
            sys.stdout.write(f"\rDownloading... {percent}% ({downloaded_gb:.2f} GB / {total_gb:.2f} GB)")
            sys.stdout.flush()
    
    print(f"Downloading to: {filepath}")
    urllib.request.urlretrieve(url, filepath, reporthook)
    print("\n✓ Download complete!")


def main():
    print("=" * 70)
    print("LLM Model Downloader - Qwen2.5-1.5B-Instruct")
    print("=" * 70)
    print(f"\nModel: {MODEL['name']}")
    print(f"Size: {MODEL['size']}")
    print(f"URL: {MODEL['url']}")
    print("=" * 70)
    
    script_dir = Path(__file__).parent
    filepath = script_dir / MODEL["filename"]
    
    if filepath.exists():
        print(f"\n⚠ File already exists: {filepath}")
        print(f"Size: {filepath.stat().st_size / (1024**3):.2f} GB")
        print("\n✅ Model already downloaded! No need to download again.")
        print("\n📝 To use this model, set in docker-compose.yml:")
        print("   environment:")
        print("     - LLM_ENABLED=true")
        print(f"     - LLM_MODEL_PATH=./models/{MODEL['filename']}")
        return
    
    print(f"\n📥 Starting download...")
    print("This may take a while depending on your connection speed...\n")
    
    try:
        download_with_progress(MODEL["url"], str(filepath))
        
        print("\n" + "=" * 70)
        print("✅ Model downloaded successfully!")
        print("=" * 70)
        print(f"\nFile saved to: {filepath}")
        print(f"Size: {filepath.stat().st_size / (1024**3):.2f} GB")
        
        print("\n📝 Next steps:")
        print("1. Update docker-compose.yml:")
        print("   environment:")
        print("     - LLM_ENABLED=true")
        print(f"     - LLM_MODEL_PATH=./models/{MODEL['filename']}")
        print("\n2. Restart backend:")
        print("   docker-compose restart backend")
        print("\n" + "=" * 70)
        
    except KeyboardInterrupt:
        print("\n\n⚠ Download cancelled by user")
        if filepath.exists():
            filepath.unlink()
            print("Partial file removed.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if filepath.exists():
            filepath.unlink()
            print("Partial file removed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
