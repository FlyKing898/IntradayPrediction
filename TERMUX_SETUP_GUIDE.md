# Termux Setup Guide for Intraday Trading Prediction Model

## Prerequisites
- Android device with Termux installed (download from F-Droid or GitHub)
- Stable internet connection
- At least 500MB free storage space

## Step 1: Install Termux
1. Download Termux from F-Droid (recommended) or GitHub
2. Open Termux and grant storage permissions:
   ```bash
   termux-setup-storage
   ```

## Step 2: Run Setup Script
1. Copy the `setup_termux.sh` script to your device
2. Make it executable and run:
   ```bash
   chmod +x setup_termux.sh
   ./setup_termux.sh
   ```
   
   **OR manually run these commands:**
   ```bash
   pkg update -y
   pkg upgrade -y
   pkg install -y python build-essential cmake git wget curl
   pip install --upgrade pip
   pip install requests pandas numpy pytz yfinance pandas_ta nsepy nsepython nselib tabulate
   
   # Compile ta-lib from source (this takes 5-10 minutes)
   cd ~
   wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
   tar -xzf ta-lib-0.4.0-src.tar.gz
   cd ta-lib/
   ./configure --prefix=/data/data/com.termux/files/usr
   make
   make install
   cd ~
   rm -rf ta-lib ta-lib-0.4.0-src.tar.gz
   
   pip install TA-Lib
   ```

## Step 3: Copy Project Files
1. Copy all project files from your laptop to Termux:
   - Place files in: `/storage/emulated/0/IntradayPrediction/`
   - Or use: `~/IntradayPrediction/`
   
2. Required files:
   - `nse_data_fetcher.py`
   - `candlestick_patterns.py`
   - `technical_indicators.py`
   - `multi_timeframe_analysis.py`
   - `intraday_prediction_model.py`
   - `ModelBuilder.py`
   - `example_usage.py`
   - `Sendnotification.py`
   - `AllOptionsStocks.csv`
   - `config.json` (create this with your Telegram bot credentials)

## Step 4: Create config.json
Create `config.json` file in the project directory:
```json
{
  "BOT_TOKEN": "your_telegram_bot_token",
  "CHAT_ID": "your_telegram_chat_id"
}
```

To get Telegram credentials:
1. Create a bot via @BotFather on Telegram
2. Copy the BOT_TOKEN
3. Message your bot and get your CHAT_ID from @userinfobot

## Step 5: Run the Model
Navigate to project directory and run:
```bash
cd ~/IntradayPrediction
python ModelBuilder.py
```

Or for single stock testing:
```bash
python example_usage.py
```

## Troubleshooting

### ta-lib Installation Issues
If ta-lib fails to compile:
```bash
pkg install clang
cd ~/ta-lib
make clean
./configure --prefix=/data/data/com.termux/files/usr CC=clang
make
make install
```

### Permission Denied Errors
```bash
chmod +x setup_termux.sh
```

### Storage Access Issues
```bash
termux-setup-storage
```

### Python Module Not Found
```bash
pip install <module_name>
```

## File Path Adjustments
The code uses relative paths which work in Termux. However, if you place files in external storage:
- Use: `/storage/emulated/0/IntradayPrediction/`
- Update paths in scripts if needed

## Running on Schedule (Optional)
To run the script automatically at specific times:
```bash
# Install cronie
pkg install cronie

# Edit crontab
crontab -e

# Add job (runs every 30 minutes during market hours)
*/30 9-15 * * 1-5 cd ~/IntradayPrediction && python ModelBuilder.py

# Start cron service
crond
```

## Notes
- Termux runs in background when minimized
- Keep Termux awake during long operations
- Monitor battery usage as data fetching can be intensive
- The setup script takes 10-15 minutes to complete (mainly ta-lib compilation)
