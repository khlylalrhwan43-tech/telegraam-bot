import random
import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

from config import TOKEN, ADMIN_ID, BOT_USERNAME, DAILY_GIFT
from database import *
from admin import admin_menu

logging.basicConfig(level=logging.INFO)

def user_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👤 حسابي", callback_data="account")],
        [InlineKeyboardButton("🎁 هدية يومية", callback_data="gift")],
        [InlineKeyboardButton("🎡 عجلة الحظ", callback_data="wheel")],
        [InlineKeyboardButton("👥 إحالة", callback_data="ref")],
        [InlineKeyboardButton("💰 سحب", callback_data="withdraw")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    add_user(uid)

    if uid == ADMIN_ID:
        await update.message.reply_text("👑 لوحة الإدارة", reply_markup=admin_menu())
    else:
        await update.message.reply_text("🚀 أهلاً بك", reply_markup=user_menu())

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    data = query.data

    await query.answer()

    if data == "account":
        await query.message.reply_text(f"رصيدك: {get_balance(uid)}$")

    elif data == "gift":
        if daily_gift(uid):
            update_balance(uid, DAILY_GIFT)
            await query.message.reply_text(f"🎁 +{DAILY_GIFT}$")

    elif data == "wheel":
        reward = random.choice([0,1,2,5,10])
        update_balance(uid, reward)
        await query.message.reply_text(f"🎡 ربحت {reward}$")

    elif data == "ref":
        await query.message.reply_text(f"https://t.me/{BOT_USERNAME}?start={uid}")

    elif data == "stats" and uid == ADMIN_ID:
        await query.message.reply_text(f"عدد المستخدمين: {len(get_users())}")

    elif data == "broadcast" and uid == ADMIN_ID:
        context.user_data["broadcast"] = True
        await query.message.reply_text("أرسل الرسالة")

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text

    if uid == ADMIN_ID and context.user_data.get("broadcast"):
        for u in get_users():
            try:
                await context.bot.send_message(u[0], text)
            except:
                pass

        await update.message.reply_text("✅ تم الإرسال")
        context.user_data.clear()

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT, messages))

if __name__ == "__main__":
    app.run_polling()
