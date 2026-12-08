from bale import Bot, Message

# --- تنظیمات اصلی ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2-DAEtFfGnifPvruw"  # <--- توکن خودت را اینجا بگذار
ADMIN_ID = 995076502               # <--- آیدی عددی خودت را اینجا بگذار

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات در حافظه (با بستن برنامه، این لیست‌ها خالی می‌شوند)
official_members = set()
pending_requests = {}

@client.on_message
async def handle_messages(message: Message):
    global pending_requests
    user_id = message.author.id
    text = message.text

    if not text:
        return

    # دستور شروع
    if text == "/start":
        if user_id in official_members:
            await message.reply("سلام! تو از اعضای رسمی تیم هستی. 😊")
        else:
            await message.reply("سلام! برای عضویت در تیم، دستور زیر را ارسال کن:\n/join")
        return

    # دستور درخواست عضویت
    if text == "/join":
        if user_id in official_members:
            await message.reply("تو قبلاً عضو تیم بودی!")
        else:
            pending_requests[user_id] = {"name": message.author.first_name}
            await message.reply("درخواست تو برای عضویت ارسال شد. منتظر تایید مدیر باش. ✅")
            
            admin_msg = (
                f"🔔 درخواست عضویت جدید:\n\n"
                f"👤 نام: {message.author.first_name}\n"
                f"🆔 آیدی: {user_id}\n\n"
                f"برای تایید دستور زیر را بزن:\n/accept {user_id}\n\n"
                f"برای رد کردن دستور زیر را بزن:\n/reject {user_id}"
            )
            await client.send_message(ADMIN_ID, admin_msg)
        return

    # دستور تایید توسط مدیر
    if text.startswith("/accept"):
        if user_id == ADMIN_ID:
            try:
                parts = text.split()
                target_id = int(parts[1])
                official_members.add(target_id)
                if target_id in pending_requests:
                    del pending_requests[target_id]
                await client.send_message(target_id, "تبریک! درخواست عضویت شما تایید شد. 🎉")
                await message.reply(f"✅ کاربر {target_id} تایید شد.")
            except:
                await message.reply("نحوه استفاده: /accept 123456789")
        return

    # دستور رد توسط مدیر
    if text.startswith("/reject"):
        if user_id == ADMIN_ID:
            try:
                parts = text.split()
                target_id = int(parts[1])
                if target_id in pending_requests:
                    del pending_requests[target_id]
                await client.send_message(target_id, "متأسفانه درخواست عضویت شما رد شد. ❌")
                await message.reply(f"❌ کاربر {target_id} رد شد.")
            except:
                await message.reply("نحوه استفاده: /reject 123456789")
        return

    # دستور اضافه کردن مستقیم توسط مدیر
    if text.startswith("/add"):
        if user_id == ADMIN_ID:
            try:
                target_id = int(text.split()[1])
                official_members.add(target_id)
                await client.send_message(target_id, "تو مستقیماً به عنوان عضو رسمی به تیم اضافه شدی! 🎊")
                await message.reply(f"✅ کاربر {target_id} اضافه شد.")
            except:
                await message.reply("نحوه استفاده: /add 123456789")
        return

    # دستور ارسال پیام گروهی توسط مدیر
    if text.startswith("/broadcast"):
        if user_id == ADMIN_ID:
            try:
                content = text.split(maxsplit=1)[1]
                count = 0
                for m_id in official_members:
                    try:
                        await client.send_message(m_id, f"📢 پیام مدیریت:\n\n{content}")
                        count += 1
                    except:
                        continue
                await message.reply(f"✅ پیام به {count} نفر ارسال شد.")
            except:
                await message.reply("نحوه استفاده: /broadcast سلام تیم")
        return

print("Bot is running...")
client.run()
                
