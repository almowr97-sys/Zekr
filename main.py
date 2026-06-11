import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# تفعيل سجل الأخطاء (Logging)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ⚠️ ضع هنا التوكن الخاص ببوتك من BotFather
TOKEN = "8963691174:AAFDapBdaZVLS21zzalFD9ZygEOLna5Xohw"

# ⚠️ ضع هنا الآيدي الرقمي الحقيقي لحسابك الشخصي على تيليجرام لرؤية الإحصائيات
ADMIN_ID = 8459388983 

# ملفات حفظ البيانات داخل السيرفر
USERS_FILE = "users.txt"
CHANNELS_FILE = "channels.txt"

# نص الذكر
ATHKAR_TEXT = "**سبحان الله وبحمده، سبحان الله العظيم**"

# الأوقات المتاحة بالدقائق
TIMES_IN_MINUTES = {
    "1m": 1, "5m": 5, "10m": 10, "15m": 15,
    "30m": 30, "1h": 60, "12h": 720, "24h": 1440
}

def save_id(file_name, chat_id):
    chat_id = str(chat_id)
    if not os.path.exists(file_name):
        with open(file_name, "w") as f: f.write("")
    with open(file_name, "r") as f: ids = f.read().splitlines()
    if chat_id not in ids:
        with open(file_name, "a") as f: f.write(chat_id + "\n")

def get_count(file_name):
    if not os.path.exists(file_name): return 0
    with open(file_name, "r") as f: ids = f.read().splitlines()
    return len(ids)

async def send_dhikr_job(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    try:
        await context.bot.send_message(chat_id=job.chat_id, text=ATHKAR_TEXT, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"فشل الإرسال إلى {job.chat_id}: {e}")

def get_time_keyboard(target_chat_id):
    keyboard = [
        [InlineKeyboardButton("دقيقة واحدة", callback_data=f"time_1m_{target_chat_id}"), InlineKeyboardButton("5 دقائق", callback_data=f"time_5m_{target_chat_id}")],
        [InlineKeyboardButton("10 دقائق", callback_data=f"time_10m_{target_chat_id}"), InlineKeyboardButton("15 دقيقة", callback_data=f"time_15m_{target_chat_id}")],
        [InlineKeyboardButton("30 دقيقة", callback_data=f"time_30m_{target_chat_id}"), InlineKeyboardButton("ساعة واحدة", callback_data=f"time_1h_{target_chat_id}")],
        [InlineKeyboardButton("12 ساعة", callback_data=f"time_12h_{target_chat_id}"), InlineKeyboardButton("24 ساعة", callback_data=f"time_24h_{target_chat_id}")],
        [InlineKeyboardButton("❌ إيقاف البوت", callback_data=f"time_stop_{target_chat_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)

# أمر البدء /start مع الأزرار السفلية الذكية الجديدة
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    save_id(USERS_FILE, chat_id)
    
    # أزرار كيبورد سفلية تطلب مشاركة القناة (واحدة للتفعيل المباشر وأخرى لمعرفة الآيدي فقط)
    reply_keyboard = [
        [KeyboardButton("📢 تفعيل البوت في قناتي مباشرة", request_chat=KeyboardButtonRequestChat(request_id=1, chat_is_channel=True))],
        [KeyboardButton("🆔 معرفة ID قناتي فقط", request_chat=KeyboardButtonRequestChat(request_id=2, chat_is_channel=True))]
    ]
    reply_markup_reply = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True, one_time_keyboard=False)
    
    # أزرار الوقت للخاص نفسه
    inline_markup = get_time_keyboard(chat_id)
    
    await update.message.reply_text(
        "مرحباً بك في بوت الأذكار التلقائي 🤍\n\n"
        "• لاختيار وقت إرسال الأذكار **في الخاص هنا**، استخدم الأزرار المرفقة بالرسالة أدناه.\n\n"
        "• لإدارة قنواتك (العامة والخاصة)، استخدم **الأزرار الكبيرة أسفل الشاشة** بكل سهولة وبدون تعقيد 👇",
        reply_markup=reply_markup_reply
    )
    
    await update.message.reply_text("⏱️ أزرار التحكم في الخاص:", reply_markup=inline_markup)

# استقبال استجابة المستخدم بعد اختياره للقناة من القائمة
async def handle_chat_shared(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_shared = update.message.chat_shared
    request_id = chat_shared.request_id
    channel_id = chat_shared.chat_id # هذا هو الآيدي الذي أرسله تيليجرام للبوت تلقائياً
    
    # تمييز آيدي القناة بإضافة -100 في البداية كما يتطلب نظام تيليجرام للاتصال بها
    if not str(channel_id).startswith("-100"):
        channel_id = int(f"-100{channel_id}")

    # الحالة الأولى: المستخدم ضغط على زر تفعيل البوت في القناة
    if request_id == 1:
        try:
            # التحقق من أن البوت مشرف في القناة أولاً
            channel_chat = await context.bot.get_chat(channel_id)
            save_id(CHANNELS_FILE, channel_id)
            
            inline_markup = get_time_keyboard(channel_id)
            await update.message.reply_text(
                f"✅ تم ربط القناة بنجاح: **{channel_chat.title}**\n\n"
                f"الآن، اختر المدة الزمنية المفضلة لإرسال الأذكار التلقائية داخل هذه القناة من الأزرار أدناه:",
                reply_markup=inline_markup,
                parse_mode="Markdown"
            )
        except Exception as e:
            await update.message.reply_text(
                f"❌ تعذر تفعيل البوت في القناة المحددة.\n\n"
                f"**السبب المحتمل:** لم تقم برفع البوت **كمشرف (Admin)** في القناة قبل اختيارها. يرجى رفعه كمشرف أولاً ثم أعد المحاولة وعمل مشاركة مجدداً.\n\n"
                f"آيدي القناة للاحتفاظ به: `{channel_id}`",
                parse_mode="Markdown"
            )
            logging.error(f"خطأ ربط القناة الذكي: {e}")
            
    # الحالة الثانية: المستخدم طلب معرفة آيدي القناة فقط
    elif request_id == 2:
        await update.message.reply_text(
            f"🆔 الآيدي الخاص بقناتك التي اخترتها هو:\n\n"
            f"`{channel_id}`\n\n"
            f"يمكنك نسخه واستخدامه في أي مكان تريده.",
            parse_mode="Markdown"
        )

# أمر الإحصائيات (للأدمن فقط)
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ عذراً، هذا الأمر مخصص لمالك البوت فقط.")
        return
    users_count = get_count(USERS_FILE)
    channels_count = get_count(CHANNELS_FILE)
    await update.message.reply_text(
        f"📊 **إحصائيات بوت الأذكار:**\n\n"
        f"👥 عدد المشتركين في الخاص: `{users_count}`\n"
        f"📢 عدد القنوات المشتركة: `{channels_count}`\n"
        f"🔹 الإجمالي الكلي: `{users_count + channels_count}`",
        parse_mode="Markdown"
    )

# معالجة الضغط على أزرار الوقت (مفتوحة للجميع)
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data_parts = query.data.split("_")
    action = data_parts[1]      
    target_chat_id = int(data_parts[2]) 

    current_jobs = context.job_queue.get_jobs_by_name(str(target_chat_id))
    for job in current_jobs: job.schedule_removal()

    if action == "stop":
        await query.edit_message_text("🛑 تم إيقاف إرسال الأذكار التلقائي بنجاح.")
        return

    minutes = TIMES_IN_MINUTES[action]
    seconds = minutes * 60

    context.job_queue.run_repeating(send_dhikr_job, interval=seconds, first=seconds, chat_id=target_chat_id, name=str(target_chat_id))

    time_labels = {
        "1m": "دقيقة واحدة", "5m": "5 دقائق", "10m": "10 دقائق", "15m": "15 دقيقة",
        "30m": "30 دقيقة", "1h": "ساعة واحدة", "12h": "12 ساعة", "24h": "24 ساعة"
    }
    await query.edit_message_text(f"🚀 تم تفعيل البوت بنجاح!\nسيتم إرسال الأذكار كل **{time_labels[action]}**.")

def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", stats))
    
    # هذا المستقبل مسؤول عن سماع رد تيليجرام عند اختيار القناة
    application.add_handler(MessageHandler(filters.CHAT_SHARED, handle_chat_shared))
    
    application.add_handler(CallbackQueryHandler(button_click, pattern="^time_"))

    print("البوت يعمل الآن بأحدث تقنيات أزرار القنوات التلقائية...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
