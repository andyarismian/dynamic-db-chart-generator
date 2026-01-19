# LLM Models Directory

## 🚀 Quick Start - Automatic Download

**Recommended method:** Use the download script for easy installation:

```bash
# Windows PowerShell
cd backend\models
python download_model.py

# Linux/Mac
cd backend/models
python3 download_model.py
```

The script will:
1. Show available model options with sizes
2. Download with progress bar
3. Provide configuration instructions automatically

---

## 📦 Available Models

### 1. SeaLLM-7B-v2.5 ⭐ **RECOMMENDED for Indonesian**
- **Size:** ~4.9 GB (Q5_K_M quantization)
- **Best for:** Indonesian language understanding
- **Strengths:** Bilingual (Indonesian + English), SQL generation
- **Runs on:** 16GB RAM with 8 threads

### 2. Llama-3.2-3B-Instruct 🚀 **Smaller & Faster**
- **Size:** ~2.3 GB (Q5_K_M quantization)
- **Best for:** Limited RAM, faster responses
- **Strengths:** Good general understanding, efficient
- **Runs on:** 8GB RAM with 4 threads

### 3. Mistral-7B-Instruct 🎯 **General Purpose**
- **Size:** ~4.8 GB (Q5_K_M quantization)
- **Best for:** Strong SQL capabilities
- **Strengths:** Excellent reasoning, versatile
- **Runs on:** 16GB RAM with 8 threads

---

## 🔧 Manual Download (Alternative)

If you prefer to download manually:

### SeaLLM (Recommended for Indonesian)
```bash
cd backend/models

# Windows PowerShell
Invoke-WebRequest -Uri "https://huggingface.co/TheBloke/SeaLLM-7B-v2.5-GGUF/resolve/main/seallm-7b-v2.5.Q5_K_M.gguf" -OutFile "seallm-7b-v2.5-q5_k_m.gguf"

# Linux/Mac
wget https://huggingface.co/TheBloke/SeaLLM-7B-v2.5-GGUF/resolve/main/seallm-7b-v2.5.Q5_K_M.gguf -O seallm-7b-v2.5-q5_k_m.gguf
```

### Llama-3.2-3B (Smaller alternative)
```bash
# Windows PowerShell
Invoke-WebRequest -Uri "https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q5_K_M.gguf" -OutFile "llama-3.2-3b-instruct-q5_k_m.gguf"

# Linux/Mac
wget https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q5_K_M.gguf -O llama-3.2-3b-instruct-q5_k_m.gguf
```

---

## ⚙️ Configuration

After downloading, update your `docker-compose.yml`:

```yaml
services:
  backend:
    environment:
      - LLM_ENABLED=true
      - LLM_MODEL_PATH=./models/seallm-7b-v2.5-q5_k_m.gguf  # Use your model filename
      - LLM_CONTEXT_LENGTH=4096
      - LLM_THREADS=8
      - LLM_BATCH_SIZE=512
      - LLM_MAX_TOKENS=1024
      - LLM_TEMPERATURE=0.2
```

Then restart backend:

```bash
docker-compose restart backend
```

---

## 🎯 How LLM is Used

The system uses **hybrid approach** for WHERE clause detection:

1. **Regex patterns** (tried first - fast)
   - For common, predictable patterns
   - Instant response
   
2. **LLM fallback** (when regex fails - flexible)
   - Understands natural language variations
   - No need to update regex patterns constantly

### Benefits:
- ✅ Understands new query patterns automatically
- ✅ Works with Indonesian and English
- ✅ Reduces maintenance (no constant regex updates)
- ✅ Still fast for common queries

### Example Queries LLM Can Handle:
```
"tampilkan untuk kategori premium"
"data dengan level tinggi"
"pengguna berstatus verified"
"yang divisinya IT"
"filter by region Jakarta"
"employees working in sales department"
```

---

## 🧪 Testing Model

Test if model loads correctly:

```bash
python -c "from llama_cpp import Llama; model = Llama(model_path='./seallm-7b-v2.5-q5_k_m.gguf', n_ctx=4096, n_threads=8); print('✓ Model loaded successfully!')"
```

---

## 🔍 Troubleshooting

### Model not loading
- Verify file path in docker-compose.yml
- Check file integrity (re-download if corrupted)
- View logs: `docker logs db_to_chart_backend`

### Out of memory
- Use smaller model (Llama-3.2-3B)
- Reduce `LLM_CONTEXT_LENGTH` to 2048
- Reduce `LLM_BATCH_SIZE` to 256
- Reduce `LLM_THREADS` to 4

### Slow inference
- Increase `LLM_THREADS` to match CPU cores
- Use smaller model for faster responses
- Consider GPU acceleration (requires CUDA build)

---

## 📝 Note

**LLM is optional.** The application works with rule-based query generation if `LLM_ENABLED=false`.

## 📚 Model Format

All models use **GGUF** (GPT-Generated Unified Format):
- Optimized for CPU inference via llama.cpp
- Quantized (Q5_K_M) for smaller size
- No GPU required (but supports GPU if available)
