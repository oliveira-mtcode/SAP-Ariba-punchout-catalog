#!/usr/bin/env python3
"""
Development server startup script for SAP Ariba Punchout Catalog
"""
import os
import sys
import uvicorn
from pathlib import Path
from config import settings


def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check if app directory exists
    if not Path("app").exists():
        print("❌ App directory not found. Please run from project root.")
        return False
    
    # Check if main.py exists
    if not Path("app/main.py").exists():
        print("❌ app/main.py not found.")
        return False
    
    # Check if config.py exists
    if not Path("config.py").exists():
        print("❌ config.py not found.")
        return False
    
    print("✅ All requirements met")
    return True


def check_ssl_certificates():
    """Check SSL certificate configuration"""
    print("🔒 Checking SSL certificates...")
    
    if settings.ssl_cert_path and settings.ssl_key_path:
        cert_path = Path(settings.ssl_cert_path)
        key_path = Path(settings.ssl_key_path)
        
        if cert_path.exists() and key_path.exists():
            print("✅ SSL certificates found")
            return True
        else:
            print("⚠️  SSL certificates not found, running in HTTP mode")
            print(f"   Certificate: {cert_path} ({'exists' if cert_path.exists() else 'missing'})")
            print(f"   Private Key: {key_path} ({'exists' if key_path.exists() else 'missing'})")
            return False
    else:
        print("⚠️  SSL configuration not set, running in HTTP mode")
        return False


def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ["logs", "static", "templates", "certs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")


def main():
    """Main startup function"""
    print("🚀 SAP Ariba Punchout Catalog - Development Server")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check SSL certificates
    ssl_available = check_ssl_certificates()
    
    # Configure server
    server_config = {
        "app": "app.main:app",
        "host": settings.app_host,
        "port": settings.app_port,
        "reload": settings.debug,
        "log_level": settings.log_level.lower(),
    }
    
    if ssl_available:
        server_config.update({
            "ssl_keyfile": settings.ssl_key_path,
            "ssl_certfile": settings.ssl_cert_path,
        })
        print(f"🔒 Starting HTTPS server on https://{settings.app_host}:{settings.app_port}")
    else:
        print(f"🌐 Starting HTTP server on http://{settings.app_host}:{settings.app_port}")
    
    print("\n📋 Available endpoints:")
    print("   • Catalog: http://localhost:8000/catalog")
    print("   • Health: http://localhost:8000/api/health")
    print("   • API Docs: http://localhost:8000/docs")
    print("\n🛑 Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        uvicorn.run(**server_config)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
