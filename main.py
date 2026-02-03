#!/usr/bin/env python3
"""
Contract Analysis and Risk Assessment Bot
Main Entry Point

A GenAI-powered legal assistant for Indian SMEs to analyze contracts,
identify risks, and provide actionable advice.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import main

if __name__ == "__main__":
    main()
