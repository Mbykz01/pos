#!/bin/bash
# Builds StorePOS into one installable program.
# Run this ON the computer/OS you want the program to work on
# (Linux build here gives you a Linux program; run it on Windows for a .exe).
#
# Usage:  ./build.sh

set -e
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "No venv found — run the setup steps in README.md §4 first."
    exit 1
fi

source venv/bin/activate

echo "Installing build tool (PyInstaller)..."
pip install --quiet -r requirements-build.txt

echo "Building..."
pyinstaller storepos.spec --noconfirm

echo ""
echo "Done. Your installable program is at:  dist/StorePOS"
echo "Copy that ONE file anywhere (USB stick, a new computer's Desktop) to install it."
echo "First run on a new computer creates its own fresh db.sqlite3 + media folder next to it."
