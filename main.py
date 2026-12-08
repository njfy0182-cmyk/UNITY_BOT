from bale import Bot, Message
from bale.handlers import CommandHandler

# --- تنظیمات اصلی ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2"  # <--- توکن ربات خودت را اینجا بگذار
ADMIN_ID = 995076502               # <--- آیدی عددی خودت را اینجا بگذار (بدون @)

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات در حافظه
official_members = set()
pending_requests = {}

@client.listen('on_ready')
async def on_ready_handler():
    print(f"Bot is ready as {client.user}!")

@client.handle(CommandHandler("start"))
async def start_command(message: Message):
    user_id = message.author.id
    if user_id in official_members:
        await message.reply("سلام! تو از اعضای رسمی تیم هستی. 😊")
    else:
        await message.reply("سلام! برای عضویت در تیم، دستور زیر را ارسال کن:\n`/join`")

@client.handle(CommandHandler("join"))
async def join_command(message: Message):
    user = message.author
    if user.id in official_members:
        await message.reply("تو قبلاً عضو تیم بودی!")
        return
    
    pending_requests[user.id] = {"name": user.first_name}
    await message.reply("درخواست تو برای عضویت ارسال شد. منتظر تایید مدیر باش. ✅")
    
    admin_msg = (
        f"🔔 درخواست عضویت جدید:\n\n"
        f"👤 نام: {user.first_name}\n"
        f"🆔 آیدی: {user.id}\n\n"
        f"برای تایید دستور زیر را بزن:\n`/accept {user.id}`\n\n"
        f"برای رد کردن دستور زیر را بزن:\n`/reject {user.id}`"
    )
    await client.send_message(ADMIN_ID, admin_msg)

@client.handle(CommandHandler("accept"))
async def accept_command(message: Message):
    if message.author.id != ADMIN_ID:
        return
    
    try:
        parts = message.text.split()
        target_id = int(parts[1])
        official_members.add(target_id)
        if target_id in pending_requests:
            del pending_requests[target_id]
        
        await client.send_message(target_id, "تبریک! درخواست عضویت شما تایید شد. 🎉")
        await message.reply(f"✅ کاربر {target_id} تایید شد و به تیم پیوست.")
    except Exception as e:
        await message.reply("نحوه استفاده صحیح: `/accept 123456789`")

@client.handle(CommandHandler("reject"))
async def reject_command(message: Message):
    if message.author.id != ADMIN_ID:
        return
    
    try:
        parts = message.text.split()
        target_id = int(parts[1])
        if target_id in pending_requests:
            del pending_requests[target_id]
        
        await client.send_message(target_id, "متأسفانه درخواست عضویت شما رد شد. ❌")
        await message.reply(f"❌ کاربر {target_id} رد شد.")
    except Exception as e:
        await message.reply("نحوه استفاده صحیح: `/reject 123456789`")

@client.handle(CommandHandler("add"))
async def add_command(message: Message):
    if message.author.id != ADMIN_ID:
        return
    
    try:
        parts = message.text.split()
        target_id = int(parts[1])
        official_members.add(target_id)
        
        await client.send_message(target_id, "تو مستقیماً به عنوان عضو رسمی به تیم اضافه شدی! 🎊")
        await message.reply(f"✅ کاربر {target_id} به لیست اعضا اضافه شد.")
    except Exception as e:
        await message.reply("نحوه استفاده صحیح: `/add 123456789`")

@client.handle(CommandHandler("broadcast"))
async def broadcast_command(message: Message):
    if message.author.id != ADMIN_ID:
        return
    
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.reply("لطفاً پیام خود را بعد از دستور بنویسید:\n`/broadcast سلام تیم`")
        return
    
    text_to_send = parts[1]
    count = 0
    for member_id in official_members:
        try:
            await client.send_message(member_id, f"📢 **پیام مدیریت:**\n\n{text_to_send}")
            count += 1
        except:
            pass
            
    await message.reply(f"✅ پیام با موفقیت به {count} عضو رسمی ارسال شد.")

# اجرای ربات
client.run()
        
