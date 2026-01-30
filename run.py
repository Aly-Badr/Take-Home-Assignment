#!/usr/bin/env python3
# Simple runner to produce baseline outputs.
# Extend this to call your own normalization/classification steps.

import subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent

def main():
    subprocess.check_call([sys.executable, str(HERE / "cleaner.py"), str(HERE / "inventory_raw.csv")])
    print("Data cleaning and validation complete.")

if __name__ == "__main__":
    main()