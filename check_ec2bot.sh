#!/bin/bash

echo "🔍 Checking Telegram EC2 Bot setup..."

# Load env variables safely
if [ -f "$HOME/telegram-EC2/.env" ]; then
  set -a
  source "$HOME/telegram-EC2/.env"
  set +a
else
  echo "❌ .env file missing"
  exit 1
fi

# 1. Check EC2 uptime
if uptime >/dev/null 2>&1; then
  echo "✅ EC2 instance is running"
else
  echo "❌ EC2 instance not responding to uptime"
fi

# 2. Check repo exists
if [ -d "$HOME/telegram-EC2" ]; then
  echo "✅ Repo folder found"
else
  echo "❌ Repo folder missing"
fi

# 3. Check virtual environment
if [ -f "$HOME/telegram-EC2/venv/bin/activate" ]; then
  echo "✅ Virtual environment exists"
else
  echo "❌ Virtual environment missing"
fi

# 4. Check dependencies
source $HOME/telegram-EC2/venv/bin/activate >/dev/null 2>&1
missing_pkgs=()
for pkg in boto3 python-telegram-bot python-dotenv; do
  pip show $pkg >/dev/null 2>&1 || missing_pkgs+=($pkg)
done
if [ ${#missing_pkgs[@]} -eq 0 ]; then
  echo "✅ Dependencies installed"
else
  echo "❌ Missing packages: ${missing_pkgs[*]}"
fi

# 5. Check systemd service file
if [ -f "/etc/systemd/system/ec2bot.service" ]; then
  echo "✅ systemd service file exists"
else
  echo "❌ systemd service file missing"
fi

# 6. Check service status
if systemctl is-active --quiet ec2bot.service; then
  echo "✅ ec2bot.service is active (running)"
else
  echo "❌ ec2bot.service not running"
fi

# 7. Check service enabled
if systemctl is-enabled --quiet ec2bot.service; then
  echo "✅ ec2bot.service is enabled (auto-start)"
else
  echo "❌ ec2bot.service is not enabled on boot"
fi

# 8. Telegram ping test
echo "📡 Sending /status to Telegram bot..."
response=$(curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d chat_id="${TELEGRAM_USER_ID}" \
  -d text="/status")

if [[ $response == *"\"ok\":true"* ]]; then
  echo "✅ Telegram bot received /status command (check your Telegram for reply)"
else
  echo "❌ Failed to send /status to Telegram bot"
  echo "   Response: $response"
fi

echo "🔎 Done!"
