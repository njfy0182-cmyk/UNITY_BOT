import asyncio
from bale import Bot

# --- تنظیمات اصلی ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2-DAEtFfGnifPvruw"  # <--- حتماً توکن خودت را اینجا بگذار
ADMIN_ID = 995076502               # <--- حتماً آیدی عددی خودت را اینجا بگذار

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات در حافظه
official_members = set()
pending_requests = {}

async def handle_messages(message):
    text = message.text
    user_id = message.author.id

    if not text:
        return

    # دستور استارت
    if text == "/start":
        if user_id in official_members:
            await message.reply("سلام! تو از اعضای رسمی تیم هستی. 😊")
        else:
            await message.reply("برای عضویت، دستور /join را بفرست.")

    # درخواست عضویت
    elif text == "/join":
        if user_id in official_members:
            await message.reply("تو قبلاً عضو هستی.")
            return
        
        pending_requests[user_id] = {"name": message.author.first_name}
        await message.reply("درخواست شما ارسال شد. منتظر تایید مدیر باشید. ✅")
        
        await client.send_message(ADMIN_ID, f"🔔 درخواست جدید:\nنام: {message.author.first_name}\nآیدی: {user_id}\n\nبرای تایید: `/accept {user_id}`\nبرای رد: `/reject {user_id}`")

    # تایید توسط مدیر
    elif text.startswith("/accept"):
        if user_id == ADMIN_ID:
            try:
                target = int(text.split()[1])
                official_members.add(target)
                if target in pending_requests: del pending_requests[target]
                await client.send_message(target, "تبریک! شما عضو تیم شدید. 🎉")
                await client.send_message(ADMIN_ID, f"✅ کاربر {target} تایید شد.")
            except:
                await client.send_message(ADMIN_ID, "استفاده غلط. مثال: `/accept 12345`")
        
    # رد توسط مدیر
    elif text.startswith("/reject"):
        if user_id == ADMIN_ID:
            try:
                target = int(text.split()[1])
                if target in pending_requests: del pending_requests[target]
                await client.send_message(target, "متأسفانه درخواست شما رد شد. ❌")
                await client.send_message(ADMIN_ID, f"❌ کاربر {target} رد شد.")
            except:
                await client.send_message(ADMIN_ID, "استفاده غلط. مثال: `/reject 12345`")

    # اضافه کردن دستی توسط مدیر
    elif text.startswith("/add"):
        if user_id == ADMIN_ID:
            try:
                target = int(text.split()[1])
                official_members.add(target)
                await client.send_message(ADMIN_ID, f"✅ کاربر {target} اضافه شد.")
                await client.send_message(target, "تو مستقیماً به تیم اضافه شدی! 🎊")
            except:
                await client.send_message(ADMIN_ID, "استفاده غلط. مثال: `/add 12345`")

    # ارسال پیام گروهی (Broadcasting)
    elif text.startswith("/broadcast"):
        if user_id == ADMIN_ID:
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                await client.send_message(ADMIN_ID, "لطفاً پیام خود را بنویسید. مثال: `/broadcast سلام تیم`")
                return
            
            msg_content = parts[1]
            count = 0
            for m_id in official_members:
                try:
                    await client.send_message(m_id, f"📢 **پیام مدیریت:**\n\n{msg_content}")
                    count += 1
                except:
                    pass
            await client.send_message(ADMIN_ID, f"✅ پیام به {count} نفر ارسال شد.")

# تابع اصلی برای اجرای ربات
async def main():
    print("Bot is starting...")
    # استفاده از متد صحیح برای اجرای ربات در حالت async
    async with client:
        await client.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped.")
        
