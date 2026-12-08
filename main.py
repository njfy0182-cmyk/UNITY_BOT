import telebot
from telebot import types

# مشخصات ربات
BOT_TOKEN = '1076604701:J0PnHk3cAvUZ89OlHp2-DAEtFfGnifPvruw'
bot = telebot.Bot(BOT_TOKEN)

# آیدی ادمین (حتماً با آیدی خودت عوض کن)
ADMIN_ID = ‎@vector_UT

# دیتابیس‌های ربات
OFFICIAL_MEMBERS = set() # فقط اعضای تایید شده اینجا هستند
all_chat_ids = set()     # همه کسانی که با ربات چت کرده‌اند (برای مدیریت)
pending_requests = {}   # درخواست‌های در جریان

@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    all_chat_ids.add(chat_id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_join = types.KeyboardButton("📝 درخواست عضویت")
    btn_info = types.KeyboardButton("ℹ️ اطلاعات تیم")
    markup.add(btn_join, btn_info)
    
    bot.send_message(chat_id, "سلام! به سیستم مدیریت تیم خوش آمدی.", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "📝 درخواست عضویت")
def request_join(message):
    msg = bot.send_message(message.chat.id, "لطفاً نام و سطح بازی خود را بنویسید:")
    bot.register_next_step_handler(msg, process_join_step)

def process_join_step(message):
    user_info = message.text
    user_id = message.chat.id
    
    # ذخیره درخواست موقت
    pending_requests[user_id] = user_info
    
    # ارسال به ادمین برای تصمیم‌گیری
    markup = types.InlineKeyboardMarkup()
    btn_accept = types.InlineKeyboardButton("✅ تایید و عضویت", callback_data=f"accept_{user_id}")
    btn_reject = types.InlineKeyboardButton("❌ رد کردن", callback_data=f"reject_{user_id}")
    markup.add(btn_accept, btn_reject)
    
    bot.send_message(ADMIN_ID, f"🔔 درخواست جدید!\nاطلاعات: {user_info}\nآیدی: {user_id}", reply_markup=markup)
    bot.send_message(user_id, "✅ درخواست شما برای ادمین ارسال شد. منتظر تایید باشید.")

@bot.callback_query_handler(func=lambda call: call.data.startswith(('accept_', 'reject_')))
def callback_query(call):
    action, user_id = call.data.split('_')
    user_id = int(user_id)
    
    if action == 'accept':
        # اضافه کردن به لیست اعضای رسمی (بخش هویت)
        OFFICIAL_MEMBERS.add(user_id)
        bot.answer_callback_query(call.id, "تایید شد!")
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"✅ کاربر تایید و به لیست اعضا اضافه شد.")
        bot.send_message(user_id, "🎉 تبریک! شما رسماً عضو تیم شدید. حالا پیام‌های تیم را دریافت خواهید کرد.")
    else:
        bot.answer_callback_query(call.id, "رد شد!")
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"❌ درخواست رد شد.")
        bot.send_message(user_id, "❌ متاسفیم، درخواست شما تایید نشد.")

# دستور اصلی: ارسال پیام فقط به اعضای تایید شده
@bot.message_handler(commands=['broadcast'])
def broadcast(message):
    if message.chat.id == ADMIN_ID:
        msg_text = message.text.replace('/broadcast ', '')
        if not msg_text:
            bot.send_message(ADMIN_ID, "لطفا متن پیام را بنویسید.")
            return
        
        count = 0
        # اینجا فیلتر هویت اعمال می‌شود: فقط MEMBERS
        for member_id in OFFICIAL_MEMBERS:
            try:
                bot.send_message(member_id, f"📢 **پیام جدید از مدیریت:**\n\n{msg_text}")
                count += 1
            except:
                pass
        bot.send_message(ADMIN_ID, f"✅ پیام فقط به {count} عضو رسمی ارسال شد.")
    else:
        bot.send_message(message.chat.id, "شما دسترسی ادمین ندارید.")

@bot.message_handler(func=lambda message: message.text == "ℹ️ اطلاعات تیم")
def team_info(message):
    bot.send_message(message.chat.id, "این تیم برای بازیکنان تایید شده است.")

print("Bot is running with Identity System...")
bot.infinity_polling()
  
