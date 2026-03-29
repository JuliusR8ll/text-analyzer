"""
conftest.py
-----------
Adds the src/ directory to sys.path so that pytest can import the
source modules without installing the package.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
