#!/usr/bin/env python3
"""
Setup and Initialization Script
Runs on any system (Windows, Linux, macOS) to prepare the application for deployment
"""

import os
import sys
import shutil
import platform
from pathlib import Path

# Color codes for output
class Color:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Color.BLUE}{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}{Color.END}\n")

def print_success(text):
    print(f"{Color.GREEN}✓ {text}{Color.END}")

def print_warning(text):
    print(f"{Color.YELLOW}⚠ {text}{Color.END}")

def print_error(text):
    print(f"{Color.RED}✗ {text}{Color.END}")

def get_project_root():
    """Get project root directory"""
    return Path(__file__).parent

def check_python_version():
    """Check if Python version is 3.12+"""
    print_header("Checking Python Version")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 12:
        print_success(f"Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print_error(f"Python 3.12+ required, found {version.major}.{version.minor}")
        return False

def detect_os():
    """Detect operating system"""
    print_header("Detecting Operating System")
    system = platform.system()
    release = platform.release()
    print_success(f"Detected: {system} {release}")
    return system

def check_dependencies():
    """Check if required dependencies are installed"""
    print_header("Checking Dependencies")
    
    try:
        import pip
        print_success("pip is available")
    except ImportError:
        print_error("pip not found. Install with: python -m ensurepip")
        return False
    
    try:
        import venv
        print_success("venv is available")
    except ImportError:
        print_error("venv not found")
        return False
    
    return True

def setup_venv():
    """Create and activate virtual environment"""
    print_header("Setting Up Virtual Environment")
    
    project_root = get_project_root()
    venv_path = project_root / ".venv"
    
    if venv_path.exists():
        print_warning(f"Virtual environment already exists at {venv_path}")
        response = input("Recreate it? (y/n): ").strip().lower()
        if response == 'y':
            shutil.rmtree(venv_path)
        else:
            print_success("Using existing virtual environment")
            return True
    
    print("Creating virtual environment...")
    import venv
    venv.create(venv_path, with_pip=True)
    print_success(f"Virtual environment created at {venv_path}")
    return True

def install_dependencies():
    """Install project dependencies"""
    print_header("Installing Dependencies")
    
    project_root = get_project_root()
    venv_path = project_root / ".venv"
    
    # Determine pip executable path
    if platform.system() == "Windows":
        pip_path = venv_path / "Scripts" / "pip.exe"
    else:
        pip_path = venv_path / "bin" / "pip"
    
    print(f"Using pip: {pip_path}")
    
    if not pip_path.exists():
        print_error(f"pip not found at {pip_path}")
        return False
    
    print("Installing project dependencies...")
    os.system(f'"{pip_path}" install -e "{project_root}"')
    print_success("Dependencies installed")
    return True

def setup_environment_file():
    """Create .env file from example"""
    print_header("Setting Up Configuration File")
    
    project_root = get_project_root()
    env_file = project_root / ".env"
    env_example = project_root / ".env.example"
    
    if env_file.exists():
        print_warning(f".env already exists at {env_file}")
        response = input("Overwrite with example? (y/n): ").strip().lower()
        if response != 'y':
            print_success("Keeping existing .env file")
            return True
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print_success(f".env created from example at {env_file}")
        print("\n⚠ IMPORTANT: Edit .env with your configuration:")
        print(f"  - Set IMAP_HOST, credentials")
        print(f"  - Set GOOGLE_API_KEY (if using LLM)")
        print(f"  - Change DEFAULT_ADMIN_PASSWORD for production")
        return True
    else:
        print_error(f".env.example not found at {env_example}")
        return False

def create_directories():
    """Create required directories"""
    print_header("Creating Required Directories")
    
    project_root = get_project_root()
    directories = [
        project_root / "logs",
    ]
    
    for directory in directories:
        directory.mkdir(exist_ok=True)
        print_success(f"Directory ready: {directory}")

def validate_installation():
    """Validate installation by importing modules"""
    print_header("Validating Installation")
    
    project_root = get_project_root()
    app_dir = project_root / "app"
    if str(app_dir) not in sys.path:
        sys.path.insert(0, str(app_dir))
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    try:
        from backend.main import app
        print_success("FastAPI app imports successfully")
    except Exception as e:
        print_error(f"Failed to import FastAPI app: {e}")
        return False
    
    try:
        from backend.src.climain import main
        print_success("CLI imports successfully")
    except Exception as e:
        print_error(f"Failed to import CLI: {e}")
        return False
    
    try:
        from backend.src.Models.database import DB_PATH, get_db_connection
        print_success(f"Database module imports successfully")
        print(f"  Database path: {DB_PATH}")
    except Exception as e:
        print_error(f"Failed to import database module: {e}")
        return False
    
    return True

def print_summary():
    """Print setup summary and next steps"""
    print_header("Setup Complete!")
    
    project_root = get_project_root()
    
    print(f"{Color.GREEN}System-Independent Setup Successful!{Color.END}\n")
    print("Next Steps:")
    print(f"  1. Edit configuration: {project_root / '.env'}")
    print(f"     • Set IMAP_HOST and credentials")
    print(f"     • Set GOOGLE_API_KEY (optional)")
    print(f"     • Change DEFAULT_ADMIN_PASSWORD")
    print()
    print("  2. Run the application:")
    print(f"     • CLI: make run")
    print(f"     • API: uvicorn backend.main:app --reload")
    print()
    print("  3. For production deployment:")
    print(f"     • See docs/DEPLOYMENT.md for detailed instructions")
    print()
    print(f"Database Location: {project_root / 'mail.db'}")
    print(f"Logs Location: {project_root / 'logs'}")
    print()
    print("Documentation:")
    print("  - docs/APPLICATION.md (Features & Usage)")
    print("  - docs/ARCHITECTURE.md (System Design)")
    print("  - docs/DEPLOYMENT.md (Production Setup)")
    print()

def main():
    """Main setup flow"""
    print(f"\n{Color.BLUE}{'='*70}")
    print("  Multi-Tenant IMAP Email Manager - System Setup")
    print(f"{'='*70}{Color.END}\n")
    
    steps = [
        ("Python Version", check_python_version),
        ("Operating System", detect_os),
        ("Dependencies", check_dependencies),
        ("Virtual Environment", setup_venv),
        ("Project Dependencies", install_dependencies),
        ("Configuration File", setup_environment_file),
        ("Required Directories", create_directories),
        ("Installation Validation", validate_installation),
    ]
    
    for step_name, step_func in steps:
        try:
            result = step_func()
            if not result:
                print_error(f"Setup failed at: {step_name}")
                sys.exit(1)
        except KeyboardInterrupt:
            print_error("\nSetup cancelled by user")
            sys.exit(1)
        except Exception as e:
            print_error(f"Error during {step_name}: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    print_summary()

if __name__ == "__main__":
    if len(sys.argv) == 1:
        try:
            main()
        except Exception as e:
            print_error(f"Setup failed: {e}")
            sys.exit(1)
    else:
        from setuptools import setup
        setup()
