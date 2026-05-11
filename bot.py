import re
import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatMemberStatus

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
MAIN_GROUP = os.getenv("MAIN_GROUP")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

def is_valid_format(text: str) -> bool:
    pattern = re.compile(
        r"^(#Selling|#Buying)\s*[\r\n]+"
        r"Chain:\s*.+[\r\n]+"
        r"Amount\[USDT(?:/USDC)?\]:\s*.+[\r\n]+"
        r"Amount\[INR\]:\s*.+[\r\n]+"
        r"Rate\[INR(?:/USDT)?\]:\s*.+[\r\n]+"
        r"Payment Method:\s*.+",
        re.IGNORECASE
    )
    return bool(pattern.match(text.strip()))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot Active!\n/escrow @username - Create escrow link")

async def escrow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 1:
        await update.message.reply_text("Usage: /escrow @buyer")
        return
    buyer = context.args[0]
    if not buyer.startswith("@"):
        await update.message.reply_text("Username @ se start hona chahiye")
        return
    try:
        invite = await context.bot.create_chat_invite_link(
            chat_id=MAIN_GROUP,
            member_limit=3
        )
        sender = update.message.from_user
        seller = f"@{sender.username}" if sender.username else sender.first_name
        await update.message.reply_text(
            f"ESCROW CREATED\n\n"
            f"Buyer: {buyer}\n"
            f"Seller: {seller}\n"
            f"Admin: {ADMIN_USERNAME}\n\n"
            f"Link: {invite.invite_link}"
        )
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def filter_msgs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text or msg.text.startswith("/"):
        return
    try:
        member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
        if member.status in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]:
            return
    except:
        pass
    if not is_valid_format(msg.text):
        try:
            await msg.delete()
        except:
            pass

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("escrow", escrow))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_msgs))
    logger.info("Bot started polling...")
    app.run_polling()

if __name__ == "__main__":
    main()
