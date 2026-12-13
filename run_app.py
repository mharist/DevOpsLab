"""
Human-Written vs. AI-Generated Code Reliability & Vulnerability Inspector
Unified Application Launcher (ISSRE 2025 Extension)
"""

import sys
import os

# Ensure workspace root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import app

def main():
    print("=" * 75)
    print(" 🛡️  HUMAN vs. AI CODE RELIABILITY & VULNERABILITY INSPECTOR")
    print("    IEEE ISSRE 2025 Research Replication & Predictive Detection Engine")
    print("=" * 75)
    print(" [BACKEND]  Flask REST API active on http://127.0.0.1:5000/api")
    print(" [FRONTEND] Interactive Dashboard active on http://127.0.0.1:5000/")
    print(" [ANGULAR]  Full Angular source code located in /frontend/")
    print("            To run Angular dev server separately:")
    print("            cd frontend && npm install && npm start")
    print("=" * 75)
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    print(f" Starting server on http://{host}:{port} ... (Press Ctrl+C to stop)\n")
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    main()
