#!/usr/bin/env python3
"""
MBN Expansion Predictor - Setup and Run Script
Works on Windows, Linux, and macOS
"""

import subprocess
import sys
import os

def run_command(cmd, description=None):
    """Run a shell command and handle errors"""
    if description:
        print(f"\n{description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        return False

def main():
    print("=" * 50)
    print("MBN Expansion Analysis Web App")
    print("=" * 50)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"Python version: {sys.version}")
    print(f"Working directory: {script_dir}")
    
    # Check and install required packages only if missing
    print("\nChecking required packages...")
    packages = ["streamlit", "pandas", "numpy", "scikit-learn"]
    missing_packages = []
    
    for package in packages:
        try:
            __import__(package if package != "scikit-learn" else "sklearn")
            print(f"  ✓ {package} is already installed")
        except ImportError:
            print(f"  ✗ {package} is missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nInstalling missing packages: {', '.join(missing_packages)}")
        for package in missing_packages:
            if not run_command(f"{sys.executable} -m pip install {package}", f"Installing {package}"):
                print(f"Warning: Failed to install {package}")
    else:
        print("\nAll packages are already installed!")
    
    # Run Streamlit app
    print("\n" + "=" * 50)
    print("Starting Streamlit application...")
    print("=" * 50)
    print("\nThe app will open in your browser at http://localhost:8501")
    print("Press Ctrl+C to stop the server\n")
    
    os.system(f"{sys.executable} -m streamlit run mbn_app.py")

if __name__ == "__main__":
    main()
