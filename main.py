from bale import Bot
import time

# --- تنظیمات ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2-DAEtFfGnifPvruw" 
ADMIN_ID = 995076502

client = Bot(token=BOT_TOKEN)

print("Bot is running... Press Ctrl+C to stop")

# یک لیست ساده برای ذخیره پیام‌های خوانده شده (تا تکراری نباشند)
last_update_id = 0

while True:
    try:
        # گرفتن آپدیت‌ها (پیام‌های جدید)
        updates = client.get_updates()
        
        for update in updates:
            # اگر پیام جدید است
            if update.id > last_update_id:
                last_update_id = update.id
                
                msg = update.message
                user_id = msg.author.id
                text = msg.text

                print(f"New message from {user_id}: {text}")

                # دستورات اصلی
                if text == "/start":
                    client.send_message(user_id, "سلام! ربات با موفقیت فعال شد. ✅")
                
                elif text == "/join":
                    client.send_message(user_id, "درخواست شما ثبت شد. منتظر تایید باشید.")
                    client.send_message(ADMIN_ID, f"🔔 درخواست جدید از: {user_id}")

                elif text == "/test":
                    client.send_message(user_id, "تست انجام شد!")

        time.sleep(1) # یک ثانیه صبر کن و دوباره چک کن

    except Exception as e:
        print(f"Error occurred: {e}")
        time.sleep(5)
        
