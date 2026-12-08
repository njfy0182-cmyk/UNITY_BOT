from bale import Bot

# --- تنظیمات اصلی ---
BOT_TOKEN = "1076604701:J0PnHk3cAvUZ89OlHp2"  # <--- حتماً توکن خودت را اینجا بگذار
ADMIN_ID = 995076502               # <--- حتماً آیدی عددی خودت را اینجا بگذار

client = Bot(token=BOT_TOKEN)

# ذخیره اطلاعات در حافظه
official_members = set()
pending_requests = {}

# --- هندلرها (Handlers) ---

@client.handle_command("start")
async def start(message):
    if message.author.id in official_members:
        await message.reply("سلام! تو از اعضای رسمی تیم هستی. 😊")
    else:
        await message.reply("برای عضویت، دستور /join را بفرست.")

@client.handle_command("join")
async def join_request(message):
    user_id = message.author.id
    if user_id in official_members:
        await message.reply("تو قبلاً عضو هستی.")
        return
    
    pending_requests[user_id] = {"name": message.author.first_name}
    await message.reply("درخواست شما ارسال شد. منتظر تایید مدیر باشید. ✅")
    
    admin_msg = (
        f"🔔 درخواست جدید:\n\n"
        f"👤 نام: {message.author.first_name}\n"
        f"🆔 آیدی: {user_id}\n\n"
        f"برای تایید: `/accept {user_id}`\n"
        f"برای رد: `/reject {user_id}`"
    )
    await client.send_message(ADMIN_ID, admin_msg)

@client.handle_command("accept")
async def accept_user(message):
    if message.author.id == ADMIN_ID:
        try:
            target = int(message.text.split()[1])
            official_members.add(target)
            if target in pending_requests: del pending_requests[target]
            await client.send_message(target, "تبریک! شما عضو تیم شدید. 🎉")
            await client.send_message(ADMIN_ID, f"✅ کاربر {target} تایید شد.")
        except:
            await client.send_message(ADMIN_ID, "استفاده غلط. مثال: `/accept 12345`")

@client.handle_command("reject")
async def reject_user(message):
    if message.author.id == ADMIN_ID:
        try:
            target = int(message.text.split()[1])
            if target in pending_requests: del pending_requests[target]
            await client.send_message(target, "متأسفانه درخواست شما رد شد. ❌")
            await client.send_message(ADMIN_ID, f"❌ کاربر {target} رد شد.")
        except:
            await client.send_message(ADMIN_ID, "استفاده غلط. مثال: `/reject 12345`")

@client.handle_command("add")
async def add_manual(message):
    if message.author.id == ADMIN_ID:
        try:
            target = int(message.text.split()[1])
            official_members.add(target)
            await client.send_message(ADMIN_ID, f"✅ کاربر {target} اضافه شد.")
            
