#!/usr/bin/env python3
"""
🚀 Gemma 3 Chess Arena - Unified Launcher
Single script to run training, server, or GUI for the chess arena.
"""

import subprocess
import sys
import os
import time
import argparse

def check_dependencies():
    """Check if required packages are installed"""
    required_deps = []
    optional_deps = []
    
    # Check required dependencies
    try:
        import torch
        required_deps.append("✓ PyTorch")
    except ImportError:
        required_deps.append("❌ PyTorch")
    
    try:
        import transformers
        required_deps.append("✓ Transformers")
    except ImportError:
        required_deps.append("❌ Transformers")
    
    try:
        import fastapi
        required_deps.append("✓ FastAPI")
    except ImportError:
        required_deps.append("❌ FastAPI")
    
    try:
        import pygame
        required_deps.append("✓ Pygame")
    except ImportError:
        required_deps.append("❌ Pygame")
    
    try:
        import chess
        required_deps.append("✓ python-chess")
    except ImportError:
        required_deps.append("❌ python-chess")
    
    # Check optional dependencies
    try:
        # Import unsloth in a way that avoids the warning
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import unsloth
        optional_deps.append("✓ Unsloth (optional)")
    except (ImportError, NotImplementedError):
        optional_deps.append("ℹ️ Unsloth not available (Intel GPU fallback active)")
    
    try:
        import peft
        optional_deps.append("✓ PEFT")
    except ImportError:
        optional_deps.append("❌ PEFT")
    
    # Print status
    for dep in required_deps:
        print(f"  {dep}")
    for dep in optional_deps:
        print(f"  {dep}")
    
    # Check if any required dependencies are missing
    missing_required = [dep for dep in required_deps if dep.startswith("❌")]
    
    if missing_required:
        print("Install missing dependencies: pip install -r requirements.txt")
        return False
    else:
        print("✓ All required dependencies found")
        return True

def check_model():
    """Check if trained model exists"""
    model_path = "./chess_gemma_model"
    if os.path.exists(model_path):
        print(f"✓ Trained model found at {model_path}")
        return True
    else:
        print(f"⚠️ Model not found at {model_path}")
        return False

def run_training():
    """Run model training with automatic fallback for Intel GPUs"""
    print("🧠 Starting Chess Model Training...")
    print("=" * 50)
    
    if not check_dependencies():
        return False
    
    # Try different training scripts in order of preference
    training_scripts = [
        ("train.py", "Unsloth optimized training"),
        ("train_fallback.py", "Standard transformers + PEFT"),
        ("train_intel.py", "Intel GPU compatible training")
    ]
    
    for script, description in training_scripts:
        if not os.path.exists(script):
            continue
            
        print(f"\\n🚀 Attempting: {description}")
        print(f"Script: {script}")
        
        try:
            result = subprocess.run([sys.executable, script], check=True)
            print("=" * 50)
            print("🎯 Training completed successfully!")
            print("Model saved and ready for inference!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"⚠️ {script} failed: {e}")
            if script == training_scripts[-1][0]:  # Last script
                print("❌ All training methods failed")
                return False
            else:
                print(f"Trying next method...")
                continue
                
        except KeyboardInterrupt:
            print("\\n⚠️ Training interrupted")
            return False
    
    print("❌ No training scripts found")
    return False

def run_server():
    """Run FastAPI server"""
    print("⚡ Starting Chess Intelligence Server...")
    print("=" * 50)
    
    if not check_dependencies():
        return False
    
    has_model = check_model()
    if not has_model:
        print("\\n⚠️ Server will start but AI predictions require a trained model.")
        print("Run training first: python run.py train")
    
    try:
        print("🚀 Server starting on http://127.0.0.1:8000")
        print("📖 API docs: http://127.0.0.1:8000/docs")
        print("=" * 50)
        print("Press Ctrl+C to stop")
        print()
        
        result = subprocess.run([
            sys.executable, "-m", "uvicorn",
            "server_simple:app",
            "--host", "127.0.0.1",
            "--port", "8000",
            "--reload"
        ], check=True)
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Server failed: {e}")
        return False
    except KeyboardInterrupt:
        print("\\n⚡ Server stopped")
        return True

def run_gui():
    """Run Pygame GUI"""
    print("🎮 Starting Chess Arena GUI...")
    print("=" * 50)
    
    if not check_dependencies():
        return False
    
    # Check if server is running
    import requests
    try:
        response = requests.get("http://127.0.0.1:8000/health", timeout=3)
        if response.status_code == 200:
            print("✓ Server is running")
        else:
            print("⚠️ Server not responding properly")
    except:
        print("⚠️ Server not detected at http://127.0.0.1:8000")
        print("Start server first: python run.py server")
        
        response = input("Continue anyway? (y/n): ").lower().strip()
        if response not in ['y', 'yes']:
            return False
    
    try:
        print("🏛️ Launching Chess Arena...")
        print("Controls: SPACE=Auto Play, N=New Game")
        print("=" * 50)
        
        # Try beautiful GUI first, with fallbacks
        gui_scripts = ["gui_beautiful.py", "gui_enhanced.py", "gui_simple.py"]
        
        for gui_script in gui_scripts:
            if os.path.exists(gui_script):
                try:
                    result = subprocess.run([sys.executable, gui_script], check=True)
                    break
                except subprocess.CalledProcessError:
                    if gui_script == gui_scripts[-1]:  # Last script failed
                        raise
                    else:
                        print(f"Trying fallback GUI...")
                        continue
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ GUI failed: {e}")
        return False
    except KeyboardInterrupt:
        print("\\n🎮 GUI stopped")
        return True

def show_status():
    """Show project status"""
    print("🏛️ Gemma 3 Chess Arena - Project Status")
    print("=" * 50)
    
    # Check dependencies
    print("Dependencies:")
    try:
        import torch
        print(f"  ✓ PyTorch {torch.__version__}")
        print(f"  ✓ CUDA available: {torch.cuda.is_available()}")
    except:
        print("  ❌ PyTorch not found")
    
    try:
        import transformers
        print(f"  ✓ Transformers {transformers.__version__}")
    except:
        print("  ❌ Transformers not found")
    
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            import unsloth
        print("  ✓ Unsloth available")
    except (ImportError, NotImplementedError):
        print("  ℹ️ Unsloth not available (Intel GPU mode active)")
    
    try:
        import chess
        print("  ✓ python-chess available")
    except:
        print("  ❌ python-chess not found")
    
    try:
        import pygame
        print("  ✓ Pygame available")
    except:
        print("  ❌ Pygame not found")
    
    print()
    
    # Check model
    print("Model Status:")
    model_path = "./chess_gemma_model"
    if os.path.exists(model_path):
        print(f"  ✓ Trained model found at {model_path}")
        # Get model size
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(model_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                total_size += os.path.getsize(filepath)
        print(f"  📦 Model size: {total_size / (1024*1024):.1f} MB")
    else:
        print(f"  ❌ No trained model found")
        print(f"  💡 Run: python run.py train")
    
    print()
    
    # Check server
    print("Server Status:")
    try:
        import requests
        response = requests.get("http://127.0.0.1:8000/health", timeout=2)
        if response.status_code == 200:
            data = response.json()
            print("  ✓ Server is running")
            print(f"  🧠 Model loaded: {data.get('model_loaded', False)}")
        else:
            print("  ⚠️ Server responding but unhealthy")
    except:
        print("  ❌ Server not running")
        print("  💡 Run: python run.py server")
    
    print()
    print("Project Files:")
    files = ["train.py", "server_simple.py", "gui_simple.py", "requirements.txt"]
    for file in files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"  ✓ {file} ({size} bytes)")
        else:
            print(f"  ❌ {file} missing")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="🏛️ Gemma 3 Chess Arena Launcher")
    parser.add_argument("command", nargs="?", choices=["train", "server", "gui", "status", "help"], 
                       default="help", help="Command to run")
    
    args = parser.parse_args()
    
    if args.command == "train":
        success = run_training()
        if success:
            print("\\n🎯 Next: python run.py server")
        sys.exit(0 if success else 1)
        
    elif args.command == "server":
        success = run_server()
        sys.exit(0 if success else 1)
        
    elif args.command == "gui":
        success = run_gui()
        sys.exit(0 if success else 1)
        
    elif args.command == "status":
        show_status()
        
    else:  # help
        print("🏛️ Gemma 3 Chess Arena - AI vs AI Chess Battles")
        print("=" * 50)
        print()
        print("Usage: python run.py <command>")
        print()
        print("Commands:")
        print("  train   - Train the Gemma 3 model for chess")
        print("  server  - Start the FastAPI inference server")  
        print("  gui     - Launch the Pygame chess interface")
        print("  status  - Show project status")
        print("  help    - Show this help message")
        print()
        print("Quick Start:")
        print("1. python run.py train    # Train the AI (first time)")
        print("2. python run.py server   # Start server (separate terminal)")
        print("3. python run.py gui      # Launch chess arena")
        print()
        print("Then click 'Auto Play' to watch AI vs AI battles! 🏛️♟️")

if __name__ == "__main__":
    main()
