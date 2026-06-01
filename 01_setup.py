"""
Lesson 4: API Setup

Confirms your environment is wired up correctly:
  - the anthropic SDK is installed
  - your .env file is present and holds ANTHROPIC_API_KEY

Run it:
    python 01_setup.py
Expected:
    Setup complete. API key loaded: True
"""

from anthropic import Anthropic
from dotenv import load_dotenv
import os

load_dotenv()  # loads ANTHROPIC_API_KEY from .env

client = Anthropic()  # SDK reads the env var automatically

print("Setup complete. API key loaded:", bool(os.getenv("ANTHROPIC_API_KEY")))
