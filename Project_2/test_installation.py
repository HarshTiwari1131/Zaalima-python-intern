"""
Test script to verify Price Tracker installation
Run this before starting the main app
"""
import sys
import importlib
from pathlib import Path

def test_python_version():
    """Test Python version"""
    print("Testing Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires 3.9+")
        return False


def test_dependencies():
    """Test if all required packages are installed"""
    print("\nTesting dependencies...")
    
    required_packages = {
        'streamlit': 'Streamlit',
        'requests': 'Requests',
        'bs4': 'BeautifulSoup4',
        'selenium': 'Selenium',
        'sqlalchemy': 'SQLAlchemy',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'plotly': 'Plotly',
        'sklearn': 'Scikit-learn',
        'apscheduler': 'APScheduler',
        'dotenv': 'Python-dotenv',
    }
    
    all_ok = True
    for package, name in required_packages.items():
        try:
            importlib.import_module(package)
            print(f"✅ {name} - Installed")
        except ImportError:
            print(f"❌ {name} - Missing")
            all_ok = False
    
    return all_ok


def test_directory_structure():
    """Test if required directories exist"""
    print("\nTesting directory structure...")
    
    base_dir = Path(__file__).parent
    required_dirs = ['scrapers', 'database', 'notifications', 'analytics']
    
    all_ok = True
    for dir_name in required_dirs:
        dir_path = base_dir / dir_name
        if dir_path.exists():
            print(f"✅ {dir_name}/ - Exists")
        else:
            print(f"❌ {dir_name}/ - Missing")
            all_ok = False
    
    return all_ok


def test_config_files():
    """Test if configuration files exist"""
    print("\nTesting configuration files...")
    
    base_dir = Path(__file__).parent
    config_files = {
        'config.py': 'Configuration',
        '.env.example': 'Environment template',
        'requirements.txt': 'Dependencies list',
    }
    
    all_ok = True
    for file_name, description in config_files.items():
        file_path = base_dir / file_name
        if file_path.exists():
            print(f"✅ {description} - Exists")
        else:
            print(f"❌ {description} - Missing")
            all_ok = False
    
    # Check if .env exists
    env_file = base_dir / '.env'
    if env_file.exists():
        print(f"✅ .env file - Configured")
    else:
        print(f"⚠️  .env file - Not found (will need to configure)")
    
    return all_ok


def test_imports():
    """Test if custom modules can be imported"""
    print("\nTesting custom modules...")
    
    modules = {
        'config': 'Configuration module',
        'database.db_manager': 'Database manager',
        'scrapers': 'Scrapers package',
        'notifications': 'Notifications package',
        'analytics': 'Analytics package',
    }
    
    all_ok = True
    for module, description in modules.items():
        try:
            importlib.import_module(module)
            print(f"✅ {description} - OK")
        except Exception as e:
            print(f"❌ {description} - Error: {str(e)[:50]}")
            all_ok = False
    
    return all_ok


def test_database():
    """Test database creation"""
    print("\nTesting database...")
    
    try:
        from database.db_manager import db
        
        # Try to get settings (will create tables if needed)
        settings = db.get_or_create_settings()
        
        print(f"✅ Database - Connected")
        print(f"✅ Tables - Created")
        return True
        
    except Exception as e:
        print(f"❌ Database - Error: {str(e)[:50]}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Price Tracker Pro - Installation Test")
    print("=" * 60)
    
    results = []
    
    results.append(("Python Version", test_python_version()))
    results.append(("Dependencies", test_dependencies()))
    results.append(("Directory Structure", test_directory_structure()))
    results.append(("Config Files", test_config_files()))
    results.append(("Custom Modules", test_imports()))
    results.append(("Database", test_database()))
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("=" * 60)
    
    if all(result[1] for result in results):
        print("\n🎉 All tests passed! Ready to start the application.")
        print("\nNext steps:")
        print("1. Configure .env file (if not done)")
        print("2. Run: streamlit run app.py")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Ensure all files are in correct directories")
        print("3. Check Python version (requires 3.9+)")


if __name__ == "__main__":
    main()
