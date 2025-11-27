"""Setup script for local AI models."""
import subprocess
import sys
import requests
import time
from pathlib import Path


def check_ollama_installed():
    """Check if Ollama is installed."""
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Ollama installed: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        return False
    return False


def check_ollama_running():
    """Check if Ollama service is running."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✅ Ollama is running")
            return True
    except requests.exceptions.RequestException:
        pass
    return False


def list_ollama_models():
    """List installed Ollama models."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            if models:
                print("\n📦 Installed models:")
                for model in models:
                    print(f"   - {model.get('name', 'unknown')}")
                return [m.get('name') for m in models]
            else:
                print("   No models installed")
                return []
    except Exception as e:
        print(f"   Error: {e}")
        return []


def pull_ollama_model(model_name):
    """Pull an Ollama model."""
    print(f"\n📥 Pulling model: {model_name}")
    print("   This may take several minutes depending on your internet speed...")
    
    try:
        process = subprocess.Popen(
            ["ollama", "pull", model_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        # Stream output
        for line in process.stdout:
            print(f"   {line.strip()}")
        
        process.wait()
        
        if process.returncode == 0:
            print(f"✅ Successfully pulled {model_name}")
            return True
        else:
            error = process.stderr.read()
            print(f"❌ Error: {error}")
            return False
    except Exception as e:
        print(f"❌ Error pulling model: {e}")
        return False


def update_config(model_name):
    """Update config.yaml with the model name."""
    config_path = Path("config.yaml")
    if not config_path.exists():
        print("⚠️  config.yaml not found, skipping config update")
        return
    
    try:
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        if 'ai' not in config:
            config['ai'] = {}
        
        config['ai']['provider'] = 'ollama'
        config['ai']['model'] = model_name
        config['ai']['base_url'] = 'http://localhost:11434'
        
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
        
        print(f"✅ Updated config.yaml with model: {model_name}")
    except ImportError:
        print("⚠️  PyYAML not installed, cannot update config.yaml automatically")
    except Exception as e:
        print(f"⚠️  Error updating config: {e}")


def main():
    """Main setup function."""
    print("="*60)
    print("🏠 Local AI Model Setup")
    print("="*60)
    
    # Check Ollama installation
    print("\n🔍 Checking Ollama installation...")
    if not check_ollama_installed():
        print("❌ Ollama is not installed")
        print("\n📥 Please install Ollama:")
        print("   Windows/Mac: https://ollama.ai/download")
        print("   Linux: curl -fsSL https://ollama.ai/install.sh | sh")
        sys.exit(1)
    
    # Check if Ollama is running
    print("\n🔍 Checking if Ollama is running...")
    if not check_ollama_running():
        print("⚠️  Ollama is not running")
        print("   Starting Ollama...")
        try:
            # Try to start Ollama (background)
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)  # Wait for service to start
            if check_ollama_running():
                print("✅ Ollama started successfully")
            else:
                print("❌ Could not start Ollama. Please start it manually:")
                print("   ollama serve")
                sys.exit(1)
        except Exception as e:
            print(f"❌ Error starting Ollama: {e}")
            print("   Please start Ollama manually: ollama serve")
            sys.exit(1)
    
    # List installed models
    print("\n📦 Checking installed models...")
    installed_models = list_ollama_models()
    
    # Recommended models
    recommended_models = [
        ("deepseek-coder:6.7b", "DeepSeek Coder 6.7B - Best for code analysis (recommended)"),
        ("codellama:13b", "CodeLlama 13B - High quality, larger model"),
        ("starcoder:15b", "StarCoder 15B - Good for large codebases"),
        ("mistral:7b", "Mistral 7B - General purpose, fast"),
        ("llama3:8b", "Llama 3 8B - Latest from Meta")
    ]
    
    print("\n📋 Recommended models for code analysis:")
    for i, (model, desc) in enumerate(recommended_models, 1):
        installed = "✅" if any(model in m for m in installed_models) else "  "
        print(f"   {installed} {i}. {model}")
        print(f"      {desc}")
    
    # Ask user which model to install
    print("\n" + "="*60)
    choice = input("\nWhich model would you like to install? (1-5, or model name, or 'skip'): ").strip()
    
    if choice.lower() == 'skip':
        print("Skipping model installation")
        if installed_models:
            print(f"Using existing model: {installed_models[0]}")
            update_config(installed_models[0])
        sys.exit(0)
    
    # Determine model name
    if choice.isdigit() and 1 <= int(choice) <= len(recommended_models):
        model_name = recommended_models[int(choice) - 1][0]
    else:
        model_name = choice
    
    # Check if already installed
    if any(model_name in m for m in installed_models):
        print(f"✅ Model {model_name} is already installed")
        update_config(model_name)
        sys.exit(0)
    
    # Pull the model
    if pull_ollama_model(model_name):
        update_config(model_name)
        print("\n" + "="*60)
        print("✅ Setup completed successfully!")
        print("="*60)
        print(f"\n📝 Next steps:")
        print(f"   1. Model '{model_name}' is ready to use")
        print(f"   2. Config has been updated in config.yaml")
        print(f"   3. Run: python main.py --repo <REPO_URL> --base-url <BASE_URL>")
    else:
        print("\n❌ Failed to install model")
        sys.exit(1)


if __name__ == "__main__":
    main()

