import os
import logging
import subprocess
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# --- Setup Logging ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# --- Load environment variables ---
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
AUTHORIZED_USERS = [int(os.getenv("TELEGRAM_USER_ID", "0"))]

# --- Helper: restrict to authorized user ---
def is_authorized(update: Update) -> bool:
    return update.effective_user.id in AUTHORIZED_USERS

# --- Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    await update.message.reply_text(
        "🤖 EC2 Bot is online.\n"
        "Use /status, /stop, /reboot, /update, /rollback, /version, or /help."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    await update.message.reply_text(
        "🛠 Available commands:\n"
        "/start → Welcome message\n"
        "/status → Show EC2 uptime & host\n"
        "/stop → Stop this EC2 instance (shutdown)\n"
        "/reboot → Reboot this EC2 instance\n"
        "/update → Pull latest code, update dependencies, restart bot\n"
        "/rollback → Revert to previous commit, reinstall dependencies, restart bot\n"
        "/version → Show current git commit hash & branch\n"
        "/help → This help menu"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    try:
        uptime = subprocess.check_output("uptime -p", shell=True).decode().strip()
        instance = os.uname().nodename
        msg = f"✅ EC2 Bot is running\n📟 Host: {instance}\n⏱ {uptime}"
    except Exception as e:
        msg = f"⚠️ Error checking status: {e}"
    await update.message.reply_text(msg)

async def stop_instance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    await update.message.reply_text("⏹ Stopping this EC2 instance... Goodbye 👋")
    subprocess.Popen(["sudo", "shutdown", "-h", "now"])

async def reboot_instance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    await update.message.reply_text("🔄 Rebooting this EC2 instance...")
    subprocess.Popen(["sudo", "reboot"])

async def update_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    try:
        await update.message.reply_text("📥 Updating code and dependencies...")
        cmd = """
        cd ~/telegram-EC2 && \
        git pull && \
        /home/ubuntu/telegram-EC2/venv/bin/pip install -r requirements.txt && \
        sudo systemctl restart ec2bot.service
        """
        output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode()
        await update.message.reply_text(
            f"✅ Update complete:\n```\n{output}\n```", parse_mode="Markdown"
        )
    except subprocess.CalledProcessError as e:
        await update.message.reply_text(f"⚠️ Update failed:\n{e.output.decode()}")

async def rollback_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    try:
        await update.message.reply_text("⏪ Rolling back to previous commit...")
        cmd = """
        cd ~/telegram-EC2 && \
        git reset --hard HEAD~1 && \
        /home/ubuntu/telegram-EC2/venv/bin/pip install -r requirements.txt && \
        sudo systemctl restart ec2bot.service
        """
        output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode()
        await update.message.reply_text(
            f"✅ Rollback complete:\n```\n{output}\n```", parse_mode="Markdown"
        )
    except subprocess.CalledProcessError as e:
        await update.message.reply_text(f"⚠️ Rollback failed:\n{e.output.decode()}")

async def version_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await update.message.reply_text("🚫 Unauthorized")
        return
    try:
        cmd = """
        cd ~/telegram-EC2 && \
        git rev-parse --abbrev-ref HEAD && \
        git rev-parse --short HEAD
        """
        output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode().splitlines()
        branch = output[0] if len(output) > 0 else "unknown"
        commit = output[1] if len(output) > 1 else "unknown"
        await update.message.reply_text(
            f"📌 Version Info:\nBranch: `{branch}`\nCommit: `{commit}`",
            parse_mode="Markdown",
        )
    except subprocess.CalledProcessError as e:
        await update.message.reply_text(f"⚠️ Failed to get version:\n{e.output.decode()}")

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❓ Unknown command. Try /help")

# --- Main ---
def main():
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN missing in .env")
        return

    app = Application.builder().token(BOT_TOKEN).build()

    # Register commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("stop", stop_instance))
    app.add_handler(CommandHandler("reboot", reboot_instance))
    app.add_handler(CommandHandler("update", update_code))
    app.add_handler(CommandHandler("rollback", rollback_code))
    app.add_handler(CommandHandler("version", version_cmd))

    # Catch-all for unknown commands
    app.add_handler(MessageHandler(filters.COMMAND, unknown))

    logger.info("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
