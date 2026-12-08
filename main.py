from bale import Bot, Message
from bale.handlers import CommandHandler
import asyncio

# --- تنظیمات اصلی ---
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # توکن ربات را اینجا بگذار
ADMIN_ID = 995076502               # آیدی عددی خودت را اینجا بگذار (بدون @)

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات در حافظه (با ریست شدن ربات پاک می‌شود، اما برای شروع عالی است)
official_members = set()  # لیست آیدی‌های اعضای رسمی
pending_requests = {}     # درخواست‌های منتظر تایید: {user_id: {name, username, level}}

# --- توابع کمکی ---

async def is_admin(user_id):
    return user_id == ADMIN_ID

# --- دستورات کاربران ---

@client.handle(CommandHandler("start"))
async def start(message: Message):
    if message.author.id in official_members:
        await message.reply("سلام! تو از اعضای رسمی تیم هستی. خوش آمدی! 😊")
    else:
        await message.reply(
            "سلام! برای عضویت در تیم، لطفاً روی دکمه زیر بزن یا دستور زیر را ارسال کن:\n"
            "`/join`"
        )

@client.handle(CommandHandler("join"))
async def join_request(message: Message):
    user = message.author
    if user.id in official_members:
        await message.reply("تو قبلاً عضو تیم بودی!")
        return

    # ثبت درخواست
    pending_requests[user.id] = {
        "name": user.first_name,
        "username": f"@{user.username}" if user.username else "بدون یوزرنیم",
        "level": "نامشخص" # می‌توان در آینده فرم اضافه کرد
    }
    
    await message.reply("درخواست تو برای عضویت ارسال شد. منتظر تایید مدیر باش. ✅")
    
    # ارسال پیام به مدیر برای تایید
    admin_msg = (
        f"🔔 **درخواست عضویت جدید:**\n\n"
        f"👤 نام: {user.first_name}\n"
        f"🆔 آیدی: {user.id}\n"
        f"🔗 یوزرنیم: {pending_requests[user.id]['username']}\n\n"
        f"برای تایید دستور زیر را بزن:\n"
        f"`/accept {user.id}`\n\n"
        f"برای رد کردن دستور زیر را بزن:\n"
        f"`/reject {user.id}`"
    )
    await client.send_message(ADMIN_ID, admin_msg)

# --- دستورات مدیر ---

@client.handle(CommandHandler("accept"))
async def accept_user(message: Message):
    if not await is_admin(message.author.id):
        return

    try:
        target_id = int(message.text.split()[1])
        if target_id in pending_requests:
            official_members.add(target_id)
            del pending_requests[target_id]
            await client.send_message(target_id, "تبریک! درخواست شما تایید شد و شما عضو رسمی تیم شدید. 🎉")
            await message.reply(f"✅ کاربر {target_id} تایید شد.")
        else:
            await message.reply("این درخواست در لیست وجود ندارد.")
    except:
        await message.reply("نحوه‌ی استفاده: `/accept 123456789`")

@client.handle(CommandHandler("reject"))
async def reject_user(message: Message):
    if not await is_admin(message.author.id):
        return

    try:
        target_id = int(message.text.split()[1])
        if target_id in pending_requests:
            del pending_requests[target_id]
            await client.send_message(target_id, "متأسفانه درخواست عضویت شما رد شد. ❌")
            await message.reply(f"❌ کاربر {target_id} رد شد.")
        else:
            await message.reply("این درخواست در لیست وجود ندارد.")
    except:
        await message.reply("نحوه‌ی استفاده: `/reject 123456789`")

@client.handle(CommandHandler("add"))
async def add_manual(message: Message):
    """اضافه کردن مستقیم با آیدی عددی: /add 123456789"""
    if not await is_admin(message.author.id):
        return
    
    try:
        target_id = int(message.text.split()[1])
        official_members.add(target_id)
        await message.reply(f"✅ کاربر {target_id} مستقیماً به لیست اعضا اضافه شد.")
        await client.send_message(target_id, "تو به عنوان عضو رسمی به تیم اضافه شدی! 🎊")
    except:
        await message.reply("نحوه‌ی استفاده: `/add 123456789`")

@client.handle(CommandHandler("broadcast"))
async def broadcast(message: Message):
    """ارسال پیام به همه اعضای رسمی: /broadcast سلام تیم"""
    if not await is_admin(message.author.id):
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.reply("لطفاً پیام خود را بنویسید. مثال: `/broadcast سلام تیم`")
        return

    text_to_send = parts[1]
    count = 0
    for member_id in official_members:
        try:
            await client.send_message(member_id, f"📢 **پیام از مدیریت:**\n\n{text_to_send}")
            count += 1
        except:
            pass # اگر کاربر ربات را بلاک کرده باشد
    
    await message.reply(f"✅ پیام به {count} عضو ارسال شد.")

@client.handle(CommandHandler("members"))
async def list_members(message: Message):
    """مشاهده لیست اعضا: /members"""
    if not await is_admin(message.author.id):
        return
    
    if not official_members:
        await message.reply("هنوز هیچ عضو رسمی نداریم.")
        return
        
    list_str = "\n".join([f"🆔 {m}" for m in official_members])
    await message.reply(f"📋 **لیست اعضای رسمی:**\n\n{list_str}")

# --- شروع به کار ربات ---
print("Bot is starting...")
client.run()
