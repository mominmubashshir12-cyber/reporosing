"""
DrugRepur AI Desktop Launcher
Starts the Streamlit server and opens the browser automatically
"""

import os
import sys
import subprocess
import webbrowser
import time
import socket
from pathlib import Path


def find_free_port():
    """Find a free port on localhost."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port


def main():
    """Main launcher function."""
    print("=" * 70)
    print("🧬 DrugRepur AI - Desktop Application")
    print("=" * 70)
    print()
    print("Starting application...")
    
    # Get the application directory
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        app_dir = Path(sys._MEIPASS)
    else:
        # Running as script
        app_dir = Path(__file__).parent
    
    # Set paths
    streamlit_app = app_dir / 'app' / 'app.py'
    
    # Find free port
    port = find_free_port()
    url = f"http://localhost:{port}"
    
    print(f"✅ Starting server on {url}")
    print()
    print("⏳ This may take a few seconds...")
    print()
    
    # Start Streamlit server
    env = os.environ.copy()
    env['STREAMLIT_SERVER_HEADLESS'] = 'true'
    env['STREAMLIT_SERVER_PORT'] = str(port)
    
    try:
        process = subprocess.Popen(
            [sys.executable, '-m', 'streamlit', 'run', str(streamlit_app),
             '--server.port', str(port),
             '--server.headless', 'true',
             '--browser.gatherUsageStats', 'false'],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(app_dir)
        )
        
        # Wait for server to start
        time.sleep(3)
        
        # Open browser
        print(f"🌐 Opening browser at {url}")
        webbrowser.open(url)
        
        print()
        print("=" * 70)
        print("✅ DrugRepur AI is now running!")
        print("=" * 70)
        print()
        print("📝 Instructions:")
        print("   - The app will open in your default browser")
        print("   - Close this window to stop the application")
        print("   - Press Ctrl+C to quit")
        print()
        print("=" * 70)
        
        # Keep the process running
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down DrugRepur AI...")
        process.terminate()
        process.wait()
        print("✅ Application closed successfully")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        input("\nPress Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
