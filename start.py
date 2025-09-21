#!/usr/bin/env python3
"""
Simple startup script for the Student Prompt Board application.
Sets up environment variables and starts the Flask app.
"""

import os
import sys

def main():
    # Set default environment variables if not already set
    if not os.getenv('ADMIN_PIN'):
        os.environ['ADMIN_PIN'] = '1234'
        print("Using default ADMIN_PIN: 1234")
    
    if not os.getenv('SESSION_SECRET'):
        os.environ['SESSION_SECRET'] = 'dev-secret-change-in-production'
        print("Using default SESSION_SECRET (change in production!)")
    
    if not os.getenv('MODEL_NAME'):
        os.environ['MODEL_NAME'] = 'gpt-4o-mini'
    
    if not os.getenv('OPENAI_API_KEY'):
        print("INFO: OPENAI_API_KEY not set in environment.")
        print("You can set your API key via the web interface: Admin → 🔑 API Key")
    
    # Import and run the Flask app
    try:
        from app import app
        port = int(os.getenv('PORT', 8080))
        print(f"\nStarting Student Prompt Board on port {port}")
        print(f"Admin PIN: {os.getenv('ADMIN_PIN')}")
        print(f"Access admin at: http://localhost:{port}/admin")
        print("\nPress Ctrl+C to stop the server\n")
        
        app.run(host='0.0.0.0', port=port, debug=True)
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
