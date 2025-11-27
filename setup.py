"""Setup script for AI UI Testing Automation System."""
import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"📦 {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is 3.8+."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def check_git():
    """Check if Git is installed."""
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        print(f"✅ {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("❌ Git is not installed. Please install Git first.")
        return False


def install_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing Python dependencies...")
    return run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing Python packages"
    )


def install_playwright():
    """Install Playwright browsers."""
    print("\n🌐 Installing Playwright browsers...")
    return run_command(
        f"{sys.executable} -m playwright install chromium",
        "Installing Chromium browser"
    )


def create_env_file():
    """Create .env file if it doesn't exist (optional for local models)."""
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    print("\n📝 Creating .env file (optional for local models)...")
    try:
        with open(env_file, 'w') as f:
            f.write("# AI Provider Configuration (Optional)\n")
            f.write("# Only needed if using OpenAI/Anthropic cloud APIs\n")
            f.write("# For local models (Ollama/HuggingFace), this is not required\n\n")
            f.write("# For OpenAI (if not using local models)\n")
            f.write("# OPENAI_API_KEY=your_openai_api_key_here\n\n")
            f.write("# OR for Anthropic\n")
            f.write("# ANTHROPIC_API_KEY=your_anthropic_api_key_here\n")
        print("✅ .env file created (optional - not needed for local models)")
        return True
    except Exception as e:
        print(f"⚠️  Error creating .env file: {e}")
        return False


def main():
    """Main setup function."""
    print("="*60)
    print("🚀 AI UI Testing Automation System - Setup")
    print("="*60)
    
    # Check prerequisites
    print("\n🔍 Checking prerequisites...")
    if not check_python_version():
        sys.exit(1)
    
    if not check_git():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies")
        sys.exit(1)
    
    # Install Playwright
    if not install_playwright():
        print("\n⚠️  Failed to install Playwright browsers")
        print("   You can install them manually later with: playwright install chromium")
    
    # Create .env file
    create_env_file()
    
    print("\n" + "="*60)
    print("✅ Setup completed successfully!")
    print("="*60)
    print("\n📝 Next steps:")
    print("   1. Setup local AI model (recommended):")
    print("      python setup_local_model.py")
    print("   2. OR configure cloud API in .env (if not using local models)")
    print("   3. Run: python main.py --repo <REPO_URL> --base-url <BASE_URL>")
    print("\n📖 For more information:")
    print("   - Local models: LOCAL_MODEL_SETUP.md")
    print("   - General: README.md")


if __name__ == "__main__":
    main()

