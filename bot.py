import logging
import random
import string
from telegram import Update, Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# আপনার বট টোকেন এবং প্রাইভেট চ্যানেলের আইডি এখানে দিন
TOKEN = "8495166192:AAF4equQDsT9iCWS2IQ-x63il9IHbEi4XpY"
CHANNEL_ID_ONE = -1002632355234
CHANNEL_ID_TWO = -1002323042564

# Logging সেটআপ
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# প্রতিটি ব্যবহারকারীর অবস্থা ট্র্যাক করার জন্য একটি ডিকশনারি
user_states = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """স্টার্ট (/start) কমান্ড হ্যান্ডেল করে।"""
    user_id = update.effective_user.id
    user_states[user_id] = "waiting_for_uid"
    await update.message.reply_text(
        "আপনি যদি আমাদের একটি সম্পন্ন ফ্রিতে পেতে চান তাহলে dkwin এর আপনারই আইডি পাঠান।"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """মেসেজ হ্যান্ডেল করে।"""
    user_id = update.effective_user.id
    username = update.effective_user.username if update.effective_user.username else "N/A"

    if user_states.get(user_id) == "waiting_for_uid":
        user_uid = update.message.text
        
        # একটি র্যান্ডম অ্যাপ্রুভাল কি তৈরি করা হচ্ছে
        random_key = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

        # ব্যবহারকারীকে পেন্ডিং মেসেজ এবং কি পাঠানো হচ্ছে
        await update.message.reply_text(
            f"আপনার এটি পেন্ডিং আছে।\n\nএটি আপনার হ্যাকের অ্যাপ্রুভাল কি: `{random_key}`\nএটি দিয়ে আপনি হ্যাপি ব্যবহার করতে পারেন।"
        )

        # কনফার্ম এবং রিজেক্ট বাটন তৈরি করা
        keyboard = [
            [
                InlineKeyboardButton("কনফার্ম", callback_data=f"CONFIRM_{user_id}_{random_key}"),
                InlineKeyboardButton("রিজেক্ট", callback_data=f"REJECT_{user_id}_{random_key}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # প্রাইভেট চ্যানেলে তথ্য এবং বাটন পাঠানো হচ্ছে
        bot = Bot(TOKEN)
        message_to_channel = (
            f"নতুন ইউজার:\n"
            f"ইউজার আইডি: `{user_id}`\n"
            f"ইউজারনেম: @{username}\n"
            f"ইউআইডি: `{user_uid}`\n"
            f"অ্যাপ্রুভাল কি: `{random_key}`"
        )
        
        await bot.send_message(
            chat_id=CHANNEL_ID_ONE, 
            text=message_to_channel, 
            reply_markup=reply_markup
        )

        # ব্যবহারকারীর অবস্থা রিসেট করা
        del user_states[user_id]
    else:
        await update.message.reply_text("দয়া করে /start কমান্ডটি ব্যবহার করুন।")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ইনলাইন বাটনে ক্লিক হ্যান্ডেল করে।"""
    query = update.callback_query
    await query.answer()

    data = query.data.split('_')
    action = data[0]
    user_id = data[1]
    key = data[2]

    if action == "CONFIRM":
        # কনফার্ম বাটন চাপলে অ্যাপ্রুভাল কি দ্বিতীয় চ্যানেলে পাঠানো হচ্ছে
        bot = Bot(TOKEN)
        message_to_channel_two = f"অ্যাপ্রুভাল কি: `{key}`"
        await bot.send_message(chat_id=CHANNEL_ID_TWO, text=message_to_channel_two)
        
        # কনফার্ম হওয়ার পর প্রথম চ্যানেলের মেসেজ আপডেট করা হচ্ছে
        await query.edit_message_text(
            text=f"এই অনুরোধটি কনফার্ম করা হয়েছে। অ্যাপ্রুভাল কি: `{key}` দ্বিতীয় চ্যানেলে পাঠানো হয়েছে।"
        )
    elif action == "REJECT":
        # রিজেক্ট বাটন চাপলে প্রথম চ্যানেলের মেসেজ আপডেট করা হচ্ছে
        await query.edit_message_text(text=f"এই অনুরোধটি রিজেক্ট করা হয়েছে।")

def main() -> None:
    """বট শুরু করে।"""
    application = Application.builder().token(TOKEN).build()

    # কমান্ড এবং মেসেজ হ্যান্ডলার যোগ করা
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button_handler))

    # বট পোলিং শুরু করা
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()