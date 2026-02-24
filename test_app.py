#!/usr/bin/env python3
"""
Test script to run the application directly with Python
This allows testing before building
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Check if .env exists
if not os.path.exists('.env'):
    print("⚠️  WARNING: .env file not found!")
    print("Creating .env with default values...")
    with open('.env', 'w') as f:
        f.write("USE_SUPABASE=true\n")
        f.write("SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co\n")
        f.write("SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ\n")
    print("✓ .env file created")

# Check if virtual environment is activated
if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
    print("⚠️  WARNING: Virtual environment not activated!")
    print("Activating venv...")
    venv_path = os.path.join(os.path.dirname(__file__), 'venv')
    if os.path.exists(venv_path):
        if sys.platform == 'win32':
            activate_script = os.path.join(venv_path, 'Scripts', 'activate.bat')
            print(f"Please run: {activate_script}")
        else:
            activate_script = os.path.join(venv_path, 'bin', 'activate')
            print(f"Please run: source {activate_script}")
    else:
        print("Creating virtual environment...")
        os.system(f"{sys.executable} -m venv venv")
        print("Virtual environment created. Please activate it and run this script again.")
        sys.exit(1)

print("=" * 60)
print("🧪 TESTING SKY GALLERY APPLICATION")
print("=" * 60)
print()

# Import and run the application
try:
    print("✓ Importing application...")
    from desktop_app_ultimate import main
    
    print("✓ Starting application...")
    print("=" * 60)
    print("Application should open now. Close it to finish test.")
    print("=" * 60)
    print()
    
    main()
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nPlease install dependencies first:")
    print(f"  {sys.executable} -m pip install -r requirements.txt")
    print("\nOr activate virtual environment:")
    print("  source venv/bin/activate  # macOS/Linux")
    print("  venv\\Scripts\\activate.bat  # Windows")
    sys.exit(1)
    
except Exception as e:
    print(f"❌ Error running application: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
