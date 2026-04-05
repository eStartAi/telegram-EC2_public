# 🤖 Telegram EC2 Bot

A Telegram bot to control and monitor your AWS EC2 instance.

## Features
- `/status` → Show uptime & host
- `/stop` → Shutdown EC2
- `/reboot` → Restart EC2
- `/update` → Pull latest code, update dependencies, restart bot
- `/rollback` → Roll back one commit & restart bot
- `/version` → Show current git branch + commit hash
- `/help` → List commands

## Setup
```bash
git clone https://github.com/YOUR_USERNAME/telegram-EC2.git
cd telegram-EC2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
