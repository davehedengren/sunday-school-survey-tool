#!/usr/bin/env python3
"""
Generate a secure session secret for the Student Prompt Board application.
Run this script to generate a random secret key for production use.
"""

import secrets
import string

def generate_session_secret(length=64):
    """Generate a secure random session secret."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

if __name__ == '__main__':
    secret = generate_session_secret()
    print("Generated secure session secret:")
    print(f"SESSION_SECRET={secret}")
    print("\nCopy this value to your .env file or Replit Secrets!")
