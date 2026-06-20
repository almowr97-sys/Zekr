import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# تفعيل سجل الأخطاء (Logging)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 🔐 قراءة التوكن والآيدي من بيئة السيرفر السرية في Railway (مخفية عن GitHub)
TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", 0))

# ملفات حفظ البيانات داخل السيرفر للإحصائيات
USERS_FILE = "users.txt"
CHANNELS_FILE = "channels.txt"
GROUPS_FILE = "groups.txt"  # 📂 ملف جديد للمجموعات

# نص الذكر التلقائي
ATHKAR_TEXT = "أستغفر الله العظيم و أتوب إليه"

# ⏱️ جميع الأوقات المتاحة بالدقائق
TIMES_IN_MINUTES = {
    "1m": 1, "5m": 5, "10m": 10, "15m": 15,
    "30m": 30, "1h": 60, "6h": 360, "12h": 720, "24h": 1440
}

# دالة حفظ الآيدي في الملفات النصية ومنع التكرار
def save_id(file_name, chat_id):
    chat_id = str(chat_id)
    if not os.path.exists(file_name):
        with open(file_name, "w") as f: f.write("")
    with open(file_name, "r") as f: ids = f.read().splitlines()
    if chat_id not in ids:
        with open(file_name, "a") as f: f.write(chat_id + "\n")

# دالة حساب عدد المشتركين من الملفات
def get_count(file_name):
    if not os.path.exists(file_name): return 0
    with open(file_name, "r") as f: ids = f.read().splitlines()
    return len(ids)

# دالة إرسال الذكر التلقائي
async def send_dhikr_job(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    try:
        await context.bot.send_message(chat_id=job.chat_id, text=ATHKAR_TEXT, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"فشل الإرسال إلى {job.chat_id}: {e}")

# دالة بناء لوحة أزرار الأوقات
def get_time_keyboard(target_chat_id):
    keyboard = [
        [InlineKeyboardButton("دقيقة واحدة", callback_data=f"time_1m_{target_chat_id}"), InlineKeyboardButton("5 دقائق", callback_data=f"time_5m_{target_chat_id}")],
        [InlineKeyboardButton("10 دقائق", callback_data=f"time_10m_{target_chat_id}"), InlineKeyboardButton("15 دقيقة", callback_data=f"time_15m_{target_chat_id}")],
        [InlineKeyboardButton("30 دقيقة", callback_data=f"time_30m_{target_chat_id}"), InlineKeyboardButton("ساعة واحدة", callback_data=f"time_1h_{target_chat_id}")],
        [InlineKeyboardButton("6 ساعات", callback_data=f"time_6h_{target_chat_id}"), InlineKeyboardButton("12 ساعة", callback_data=f"time_12h_{target_chat_id}")],
        [InlineKeyboardButton("24 ساعة", callback_data=f"time_24h_{target_chat_id}"), InlineKeyboardButton("❌ إيقاف البوت", callback_data=f"time_stop_{target_chat_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)

# أمر البدء /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    save_id(USERS_FILE, chat_id)
    
    # 🔘 أزرار الكيبورد الكبيرة المحدثة لتشمل المجموعات
    reply_keyboard = [
        [KeyboardButton("📢 تفعيل البوت في قناتي مباشرة", request_chat=KeyboardButtonRequestChat(request_id=1, chat_is_channel=True))],
        [KeyboardButton("👥 تفعيل البوت في مجموعتي مباشرة", request_chat=KeyboardButtonRequestChat(request_id=2, chat_is_channel=False))],
        [KeyboardButton("🆔 معرفة ID قناة أو مجموعة فقط", request_chat=KeyboardButtonRequestChat(request_id=3, chat_is_channel=None))]
    ]
    reply_markup_reply = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True, one_time_keyboard=False)
    
    # أزرار الأوقات للشات الحالي (الخاص)
    inline_markup = get_time_keyboard(chat_id)
    
    await update.message.reply_text(
        "مرحباً بك في بوت الأذكار التلقائي 🤍\n\n"
        "• لاختيار وقت إرسال الأذكار **في الخاص هنا**، استخدم الأزرار المرفقة بالرسالة أدناه.\n\n"
        "• لإدارة قنواتك ومجموعاتك بسهولة، استخدم **الأزرار الكبيرة الظاهرة أسفل الشاشة** 👇",
        reply_markup=reply_markup_reply
    )
    
    await update.message.reply_text("⏱️ أزرار التحكم في الخاص الحالي:", reply_markup=inline_markup)

# استقبال استجابة المستخدم بعد مشاركة الشات (قناة أو مجموعة)
async def handle_chat_shared(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_shared = update.message.chat_shared
    request_id = chat_shared.request_id
    shared_chat_id = chat_shared.chat_id 
    
    # 1. حالة تفعيل قناة
    if request_id == 1:
        if not str(shared_chat_id).startswith("-100"):
            shared_chat_id = int(f"-100{shared_chat_id}")
            
        try:
            channel_chat = await context.bot.get_chat(shared_chat_id)
            save_id(CHANNELS_FILE, shared_chat_id)
            
            inline_markup = get_time_keyboard(shared_chat_id)
            await update.message.reply_text(
                f"✅ تم ربط القناة بنجاح: **{channel_chat.title}**\n\n"
                f"الآن، اختر المدة الزمنية المفضلة لإرسال الأذكار التلقائية داخل هذه القناة:",
                reply_markup=inline_markup,
                parse_mode="Markdown"
            )
        except Exception as e:
            await update.message.reply_text(
                f"❌ تعذر تفعيل البوت في القناة.\n\n"
                f"**السبب:** يجب رفع البوت **كمشرف (Admin)** في القناة أولاً.\n\n"
                f"آيدي القناة: `{shared_chat_id}`",
                parse_mode="Markdown"
            )
            logging.error(f"خطأ ربط قناة: {e}")
            
    # 2. حالة تفعيل مجموعة
    elif request_id == 2:
        # تصحيح صيغة آيدي المجموعات (Supergroups تطلب -100)
        if not str(shared_chat_id).startswith("-"):
            shared_chat_id = int(f"-100{shared_chat_id}")
            
        try:
            group_chat = await context.bot.get_chat(shared_chat_id)
            save_id(GROUPS_FILE, shared_chat_id)
            
            inline_markup = get_time_keyboard(shared_chat_id)
            await update.message.reply_text(
                f"✅ تم ربط المجموعة بنجاح: **{group_chat.title}**\n\n"
                f"الآن، اختر المدة الزمنية المفضلة لإرسال الأذكار التلقائية داخل هذه المجموعة:",
                reply_markup=inline_markup,
                parse_mode="Markdown"
            )
        except Exception as e:
            await update.message.reply_text(
                f"❌ تعذر تفعيل البوت في المجموعة.\n\n"
                f"**السبب:** يجب إضافة البوت **كعضو أو مشرف** في المجموعة أولاً.\n\n"
                f"آيدي المجموعة الاحتياطي: `{shared_chat_id}`",
                parse_mode="Markdown"
            )
            logging.error(f"خطأ ربط مجموعة: {e}")
            
    # 3. معرفة الآيدي فقط
    elif request_id == 3:
        final_id = shared_chat_id
        if not str(final_id).startswith("-"):
            final_id = f"-100{final_id}"
            
        await update.message.reply_text(
            f"🆔 الآيدي الخاص بالشات المحدد هو:\n\n"
            f"`{final_id}`",
            parse_mode="Markdown"
        )

# أمر الإحصائيات (محمي بـ آيدي المالك فقط)
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ عذراً، هذا الأمر سري ومخصص لمالك البوت فقط.")
        return
    
    users_count = get_count(USERS_FILE)
    channels_count = get_count(CHANNELS_FILE)
    groups_count = get_count(GROUPS_FILE)
    
    await update.message.reply_text(
        f"📊 **إحصائيات بوت الأذكار:**\n\n"
        f"👥 عدد المشتركين في الخاص: `{users_count}`\n"
        f"📢 عدد القنوات المشتركة: `{channels_count}`\n"
        f"👥 عدد المجموعات المشتركة: `{groups_count}`\n"
        f"🔹 الإجمالي الكلي لجهات الإرسال: `{users_count + channels_count + groups_count}`",
        parse_mode="Markdown"
    )

# معالجة الضغط على أزرار الوقت
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data_parts = query.data.split("_")
    action = data_parts[1]      
    target_chat_id = int(data_parts[2]) 

    # إزالة الجدولة القديمة لمنع تداخل الأوقات
    current_jobs = context.job_queue.get_jobs_by_name(str(target_chat_id))
    for job in current_jobs: job.schedule_removal()

    if action == "stop":
        await query.edit_message_text("🛑 تم إيقاف إرسال الأذكار التلقائي بنجاح.")
        return

    minutes = TIMES_IN_MINUTES[action]
    seconds = minutes * 60

    # جدولة المهمة التكرارية
    context.job_queue.run_repeating(send_dhikr_job, interval=seconds, first=seconds, chat_id=target_chat_id, name=str(target_chat_id))

    time_labels = {
        "1m": "دقيقة واحدة", "5m": "5 دقائق", "10m": "10 دقائق", "15m": "15 دقيقة",
        "30m": "30 دقيقة", "1h": "ساعة واحدة", "6h": "6 ساعات", "12h": "12 ساعة", "24h": "24 ساعة"
    }
    await query.edit_message_text(f"🚀 تم تفعيل البوت بنجاح!\nسيتم إرسال الأذكار كل **{time_labels[action]}**.")

def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", stats))
    
    # فلتر استقبال مشاركة الشات (قنوات أو مجموعات)
    application.add_handler(MessageHandler(filters.StatusUpdate.CHAT_SHARED, handle_chat_shared))
    
    application.add_handler(CallbackQueryHandler(button_click, pattern="^time_"))

    print("البوت الاحترافي يعمل الآن ومستعد للاستخدام في الخاص، القنوات، والمجموعات...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
