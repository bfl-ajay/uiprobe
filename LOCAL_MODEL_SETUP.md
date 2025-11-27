# 🏠 Local Model Setup Guide

This guide will help you set up a locally hosted AI model for the automation system, eliminating the need for third-party API keys.

## 🎯 Recommended Approach: Ollama (Easiest)

Ollama is the easiest way to run local models. It handles model downloads, GPU acceleration, and provides a simple API.

### Step 1: Install Ollama

**Windows:**
1. Download from https://ollama.ai/download
2. Run the installer
3. Ollama will start automatically

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Pull a Code-Focused Model

For code analysis and bug detection, we recommend these models (in order of quality):

```bash
# Best for code analysis (recommended)
ollama pull deepseek-coder:6.7b

# Alternative options:
ollama pull codellama:13b          # Meta's code model (larger, better quality)
ollama pull starcoder:15b          # BigCode's model
ollama pull mistral:7b             # General purpose, good for code
ollama pull llama3:8b              # Latest from Meta
```

**Model Size Recommendations:**
- **6-7B models**: Good balance of quality and speed, works on 8GB+ RAM
- **13-15B models**: Better quality, requires 16GB+ RAM
- **33B+ models**: Best quality, requires 32GB+ RAM or GPU

### Step 3: Verify Installation

```bash
# Check if Ollama is running
ollama list

# Test a model
ollama run deepseek-coder:6.7b "Hello, can you analyze code?"
```

### Step 4: Configure the System

Edit `config.yaml`:

```yaml
ai:
  provider: "ollama"
  model: "deepseek-coder:6.7b"  # Match the model you pulled
  base_url: "http://localhost:11434"
  temperature: 0.3
  max_tokens: 4000
```

### Step 5: Run the System

```bash
python main.py --repo <REPO_URL> --base-url <BASE_URL>
```

The system will automatically use your local Ollama model!

---

## 🔧 Alternative: HuggingFace Transformers

If you prefer direct model loading without Ollama, you can use HuggingFace Transformers.

### Step 1: Install Dependencies

```bash
pip install transformers torch accelerate
```

**For GPU support (recommended):**
```bash
# CUDA (NVIDIA)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Or CPU only
pip install torch torchvision torchaudio
```

### Step 2: Choose a Model

Recommended models from HuggingFace:

1. **DeepSeek Coder** (Best for code):
   - `deepseek-ai/deepseek-coder-6.7b-instruct`
   - `deepseek-ai/deepseek-coder-1.3b-instruct` (smaller, faster)

2. **CodeLlama**:
   - `codellama/CodeLlama-7b-Instruct-hf`
   - `codellama/CodeLlama-13b-Instruct-hf`

3. **StarCoder**:
   - `bigcode/starcoder`
   - `bigcode/starcoderbase-15b`

### Step 3: Configure

Edit `config.yaml`:

```yaml
ai:
  provider: "huggingface"
  model: "deepseek-ai/deepseek-coder-6.7b-instruct"  # HuggingFace model ID
  temperature: 0.3
  max_tokens: 4000
```

### Step 4: First Run

The first run will download the model (can be several GB). Subsequent runs will use the cached model.

---

## 📊 Model Comparison

| Model | Size | Quality | Speed | RAM Required | Best For |
|-------|------|---------|-------|--------------|----------|
| DeepSeek Coder 6.7B | 6.7B | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 8GB+ | Code analysis |
| CodeLlama 13B | 13B | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 16GB+ | Complex code |
| StarCoder 15B | 15B | ⭐⭐⭐⭐ | ⭐⭐⭐ | 16GB+ | Large codebases |
| Mistral 7B | 7B | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 8GB+ | General purpose |
| Llama 3 8B | 8B | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 8GB+ | Balanced |

## 🚀 Performance Tips

### For Faster Inference:

1. **Use GPU**: Models run 10-50x faster on GPU
   - NVIDIA GPU: Automatically detected by Ollama/Transformers
   - AMD GPU: Requires ROCm setup
   - Apple Silicon: Automatically optimized

2. **Use Smaller Models**: 6-7B models are often sufficient and much faster

3. **Adjust max_tokens**: Lower values = faster responses
   ```yaml
   ai:
     max_tokens: 2000  # Reduce from 4000 for faster responses
   ```

4. **Batch Processing**: The system processes routes sequentially, but you can optimize by testing fewer routes at once

### For Better Quality:

1. **Use Larger Models**: 13B+ models provide better analysis
2. **Lower Temperature**: More deterministic responses
   ```yaml
   ai:
     temperature: 0.1  # More focused, less creative
   ```

## 🔍 Troubleshooting

### Ollama Issues

**"Connection refused" error:**
```bash
# Start Ollama service
ollama serve

# Or on Windows, restart the Ollama service from Services
```

**Model not found:**
```bash
# List available models
ollama list

# Pull the model again
ollama pull deepseek-coder:6.7b
```

**Out of memory:**
- Use a smaller model (6.7B instead of 13B)
- Close other applications
- Reduce max_tokens in config

### HuggingFace Issues

**Model download fails:**
- Check internet connection
- Try a different model
- Manually download from HuggingFace Hub

**Out of memory:**
- Use CPU instead of GPU (slower but uses less memory)
- Use a smaller model
- Enable model quantization (8-bit or 4-bit)

**Slow inference:**
- Use GPU if available
- Use a smaller model
- Reduce max_tokens

## 📝 Example Configurations

### Minimal Setup (CPU, 8GB RAM)
```yaml
ai:
  provider: "ollama"
  model: "deepseek-coder:1.3b"  # Smaller model
  max_tokens: 2000
```

### Balanced Setup (GPU, 16GB RAM)
```yaml
ai:
  provider: "ollama"
  model: "deepseek-coder:6.7b"
  max_tokens: 4000
```

### High Quality Setup (GPU, 32GB+ RAM)
```yaml
ai:
  provider: "ollama"
  model: "codellama:13b"
  max_tokens: 4000
```

## ✅ Verification

After setup, verify everything works:

```bash
# Test Ollama connection
curl http://localhost:11434/api/tags

# Run a test
python main.py --repo https://github.com/user/simple-repo.git --base-url http://localhost:8000
```

You should see:
```
[Step 4/5] Analyzing results with AI...
Connected to Ollama at http://localhost:11434
AI analysis completed successfully
```

---

**Need Help?** Check the main README.md or open an issue.

