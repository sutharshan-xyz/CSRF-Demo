#!/usr/bin/env python3
"""
Single launcher — starts all three servers in background threads.
Run: python3 run.py
"""
import threading
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from setup_database import setup

def start_vulnerable():
    from app_vulnerable import app
    app.run(port=5000, use_reloader=False, threaded=True)

def start_secure():
    from app_secure import app
    app.run(port=5001, use_reloader=False, threaded=True)

def start_attacker():
    from attacker_server import app
    app.run(port=8000, use_reloader=False, threaded=True)

if __name__ == "__main__":
    print("=" * 50)
    print("  CSRF Demo App Launcher")
    print("=" * 50)

    # Step 1: Set up DB and tables
    print("\n[1/4] Setting up MySQL database...")
    try:
        setup()
    except Exception as e:
        print(f"\n❌ Database setup failed: {e}")
        print("   Make sure MySQL is running on port 3389.")
        print("   Check credentials in config.py (user: mrx, password: mrxz)")
        sys.exit(1)

    # Step 2: Start all three servers
    print("\n[2/4] Starting Vulnerable App    → http://localhost:5000")
    t1 = threading.Thread(target=start_vulnerable, daemon=True)
    t1.start()

    print("[3/4] Starting Secure App        → http://localhost:5001")
    t2 = threading.Thread(target=start_secure, daemon=True)
    t2.start()

    print("[4/4] Starting Attacker Server   → http://localhost:8000")
    t3 = threading.Thread(target=start_attacker, daemon=True)
    t3.start()

    print("\n" + "=" * 50)
    print("  All servers running. Press Ctrl+C to stop.")
    print("=" * 50)
    print("\n  Vulnerable App  → http://localhost:5000")
    print("  Secure App      → http://localhost:5001")
    print("  Attacker Page   → http://localhost:8000")
    print()

    try:
        # Keep main thread alive
        t1.join()
        t2.join()
        t3.join()
    except KeyboardInterrupt:
        print("\n\nStopped.")
