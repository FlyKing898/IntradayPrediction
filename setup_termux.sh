#!/bin/bash
# Termux Setup Script for Intraday Trading Prediction Model

echo "=== Setting up Intraday Trading Prediction Model on Termux ==="

# Update Termux packages
pkg update -y
pkg upgrade -y

# Install build dependencies for ta-lib
pkg install -y python build-essential cmake git wget curl

# Install pip if not available
pkg install -y python-pip

# Upgrade pip
python -m pip install --upgrade pip

# Install required Python packages
pip install requests pandas numpy pytz yfinance pandas_ta nsepy nsepython nselib

# Install ta-lib (needs to be compiled from source on Termux)
echo "=== Compiling ta-lib from source ==="
cd ~
wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/data/data/com.termux/files/usr
make
make install
cd ~
rm -rf ta-lib ta-lib-0.4.0-src.tar.gz

# Install Python ta-lib wrapper
pip install TA-Lib

# Install tabulate for markdown table generation
pip install tabulate

echo "=== Setup Complete ==="
echo "Please copy your project files to Termux and run the scripts"
