#!/usr/bin/env python3
"""
Quick start script for SAP Ariba Punchout Catalog
"""
import os
import sys
import subprocess
from pathlib import Path


def print_banner():
    """Print application banner"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                SAP Ariba Punchout Catalog                    ║
║              B2B eProcurement Integration                     ║
║                                                              ║
║  🚀 Quick Start Guide                                         ║
╚══════════════════════════════════════════════════════════════╝
    """)


def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True


def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    directories = ["logs", "static", "templates", "certs", "docs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ {directory}/")
    
    return True


def setup_environment():
    """Setup environment file"""
    print("\n⚙️  Setting up environment...")
    
    if not Path(".env").exists():
        if Path("env.example").exists():
            import shutil
            shutil.copy("env.example", ".env")
            print("   ✅ Created .env from env.example")
            print("   ⚠️  Please edit .env with your actual configuration")
        else:
            print("   ⚠️  No env.example found, creating basic .env")
            with open(".env", "w") as f:
                f.write("DEBUG=True\nLOG_LEVEL=INFO\n")
    else:
        print("   ✅ .env file already exists")
    
    return True


def run_tests():
    """Run basic tests"""
    print("\n🧪 Running tests...")
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", "tests/test_cxml_handler.py", "-v"], 
                              check=True, capture_output=True, text=True)
        print("✅ Basic tests passed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Some tests failed, but continuing...")
        print(f"   Error: {e.stderr}")
        return True  # Continue even if tests fail


def start_server():
    """Start the development server"""
    print("\n🚀 Starting development server...")
    print("   Server will be available at: http://localhost:8000")
    print("   Catalog browser: http://localhost:8000/catalog")
    print("   API documentation: http://localhost:8000/docs")
    print("\n   Press Ctrl+C to stop the server")
    print("   " + "="*50)
    
    try:
        subprocess.run([sys.executable, "start_server.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Server error: {e}")
        return False
    
    return True


def main():
    """Main quick start function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        sys.exit(1)
    
    # Setup environment
    if not setup_environment():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n⚠️  Dependency installation failed, but continuing...")
    
    # Run tests
    run_tests()
    
    # Start server
    print("\n🎉 Setup complete! Starting server...")
    start_server()


if __name__ == "__main__":
    main()
