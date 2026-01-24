"""
Setup Verification Script
Run this to verify your CompetiScout installation
"""

import sys
import importlib
from pathlib import Path


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"Python {version.major}.{version.minor}.{version.micro} - Need 3.10+")
        return False


def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        "langchain",
        "langchain_google_genai",
        "langgraph",
        "tavily",
        "bs4",
        "faiss",
        "sentence_transformers",
        "streamlit",
        "requests",
        "numpy",
        "pandas"
    ]
    
    all_installed = True
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"{package} - Installed")
        except ImportError:
            print(f"{package} - Missing")
            all_installed = False
    
    return all_installed


def check_configuration():
    """Check if configuration is set up"""
    env_file = Path(".env")
    
    if not env_file.exists():
        print(" .env file not found")
        print("   Create .env from .env.example and add your API keys")
        return False
    
    print(" .env file exists")
    
    # Check if API keys are set
    try:
        from config import Config
        
        if Config.GOOGLE_API_KEY and "your_" not in Config.GOOGLE_API_KEY:
            print(" GOOGLE_API_KEY configured")
        else:
            print(" GOOGLE_API_KEY not configured")
            return False
        
        if Config.TAVILY_API_KEY and "your_" not in Config.TAVILY_API_KEY:
            print("✅ TAVILY_API_KEY configured")
        else:
            print("❌ TAVILY_API_KEY not configured")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {str(e)}")
        return False


def check_project_structure():
    """Check if all required files exist"""
    required_files = [
        "config.py",
        "workflow.py",
        "vector_store.py",
        "app.py",
        "agents/__init__.py",
        "agents/strategist.py",
        "agents/field_agent.py",
        "agents/librarian.py",
        "agents/consultant.py"
    ]
    
    all_exist = True
    
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing")
            all_exist = False
    
    return all_exist


def test_import():
    """Test importing main components"""
    try:
        from agents import StrategistAgent, FieldAgent, LibrarianAgent, ConsultantAgent
        from workflow import CompetiScoutWorkflow
        from vector_store import VectorStoreManager
        
        print("\n✅ All modules import successfully")
        return True
    except Exception as e:
        print(f"\n❌ Import error: {str(e)}")
        return False


def main():
    """Run all verification checks"""
    
    print("="*70)
    print("🔍 CompetiScout Setup Verification")
    print("="*70)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("Configuration", check_configuration),
        ("Module Imports", test_import)
    ]
    
    results = []
    
    for check_name, check_func in checks:
        print(f"\n📋 Checking {check_name}...")
        print("-" * 70)
        result = check_func()
        results.append(result)
    
    print("\n" + "="*70)
    
    if all(results):
        print("✅ ALL CHECKS PASSED!")
        print("\n🚀 You're ready to run CompetiScout!")
        print("\nNext steps:")
        print("  1. Run the Streamlit app:")
        print("     streamlit run app.py")
        print("\n  2. Or try the examples:")
        print("     python examples.py")
    else:
        print("❌ SOME CHECKS FAILED")
        print("\nPlease fix the issues above before running CompetiScout.")
        print("\nCommon fixes:")
        print("  • Install dependencies: pip install -r requirements.txt")
        print("  • Create .env file: copy .env.example .env")
        print("  • Add API keys to .env file")
    
    print("="*70)


if __name__ == "__main__":
    main()
