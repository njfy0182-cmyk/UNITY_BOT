from bale import Bot
import asyncio

# --- تنظیمات اصلی ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2-DAEtFfGnifPvruw"  # <--- حتماً توکن خودت را اینجا بگذار
ADMIN_ID =  995076502              # <--- حتماً آیدی عددی خودت را اینجا بگذار

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات
official_members = set()
pending_requests = {}

async def is_admin(user_id):
    return user_id == ADMIN_ID

# تابع اصلی برای مدیریت پیام‌ها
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
        if await is_admin(user_id):
            try:
                target = int(text.split()[1])
                official_members.add(target)
                if target in pending_requests: del pending_requests[target]
                await client.send_message(target, "تبریک! شما عضو تیم شدید. 🎉")
                await message.reply(f"✅ کاربر {target} تایید شد.")
            except:
                await message.reply("استفاده غلط. مثال: `/accept 12345`")
        
    # رد توسط مدیر
    elif text.startswith("/reject"):
        if await is_admin(user_id):
            try:
                target = int(text.split()[1])
                if target in pending_requests: del pending_requests[target]
                await client.send_message(target, "متأسفانه درخواست شما رد شد. ❌")
                await message.reply(f"❌ کاربر {target} رد شد.")
            except:
                await message.reply("استفاده غلط. مثال: `/reject 12345`")

    # اضافه کردن دستی توسط مدیر
    elif text.startswith("/add"):
        if await is_admin(user_id):
            try:
                target = int(text.split()[1])
                official_members.add(target)
                await message.reply(f"✅ کاربر {target} اضافه شد.")
                await client.send_message(target, "تو مستقیماً به تیم اضافه شدی! 🎊")
            except:
                await message.reply("استفاده غلط. مثال: `/add 12345`")

    # ارسال پیام گروهی (Broadcasting)
    elif text.startswith("/broadcast"):
        if await is_admin(user_id):
            msg_content = text.split(maxsplit=1)[1]
            count = 0
            for m_id in official_members:
                try:
                    await client.send_message(m_id, f"📢 **پیام مدیریت:**\n\n{msg_content}")
                    count += 1
                except:
                    pass
            await message.reply(f"✅ پیام به {count} نفر ارسال شد.")

# اجرای ربات
async def main():
    print("Bot is starting...")
    # این بخش باعث می‌شود ربات به صورت مداوم پیام‌ها را چک کند
    await client.run()

if __name__ == "__main__":
    asyncio.run(main())
    
