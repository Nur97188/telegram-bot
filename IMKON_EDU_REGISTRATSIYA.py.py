

from telegram import (
    Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, filters,
    ConversationHandler, ContextTypes, CallbackQueryHandler
)

# Bosqichlar
ASK_SUBJECT, ASK_NAME, ASK_PHONE, ASK_EXTRA_PHONE = range(4)

ADMINS = [1877609557,]  # Admin telegram id

# --- /start va menyu ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["📚 Kurslar", "📆 Jadval"],
        ["📍 Manzil", "📞 Bog'lanish"],
        ["💸 Narxlar va tolov", "📘 Kursga yozilish"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text(
        text='"IMKON EDU" o‘quv markazining rasmiy botiga xush kelibsiz.',
        reply_markup=reply_markup
    )

# --- Menyu tugmalari ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Agar yozilish jarayonida bo‘lsa, bu handler ishlamasin
    if context.user_data.get('in_conversation'):
        return

    text = update.message.text

    if text == "📚 Kurslar":
        await update.message.reply_text(
            "Bizda mavjud kurslar:\n- Ingliz tili\n- Rus tili\n- Matematika\n- Fizika\n- IELTS"
        )
    elif text == "📆 Jadval":
        await update.message.reply_text(
            "Darslar jadvali:\n🕐 Ingliz tili: Dushanba-Chorshanba-Juma, 15:00\n"
            "🕐 Matematika: Seshanba-Payshanba, 16:00"
        )
    elif text == "📍 Manzil":
        await update.message.reply_text(
            "📍 Toshkent viloyati, Yuqorichirchiq tumani, Navruz savdo markazi\n"
            "🗺️ Yandex: https://yandex.ru/maps?whatshere%5Bpoint%5D=69.43836%2C41.130809"
        )
    elif text == "📞 Bog'lanish":
        await update.message.reply_text(
            "Biz bilan bog‘laning:\n📱 Tel: +998 90 123 45 67\n"
            "📸 Instagram: @imkon_edu\n💬 Telegram: @imkonedu_admin"
        )
    elif text == "💸 Narxlar va tolov":
        await update.message.reply_text(
            "💰 Kurs narxlari:\n- Ingliz tili: 300,000 so'm/oy\n- Matematika: 250,000 so'm/oy\n"
            "💳 To‘lov: Naqd, Click, Payme"
        )
    else:
        await update.message.reply_text("Iltimos, menyudan tugmalardan birini tanlang.")

    return ConversationHandler.END

# --- Kursga yozilish ---
async def ask_subject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['in_conversation'] = True  # jarayon boshlandi

    keyboard = [
        [InlineKeyboardButton("Ingliz tili", callback_data='Ingliz tili')],
        [InlineKeyboardButton("Rus tili", callback_data='Rus tili')],
        [InlineKeyboardButton("Matematika", callback_data='Matematika')],
        [InlineKeyboardButton("Fizika", callback_data='Fizika')],
        [InlineKeyboardButton("IELTS", callback_data='IELTS')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("📚 Qaysi fanga yozilmoqchisiz?", reply_markup=reply_markup)
    return ASK_SUBJECT

async def subject_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data['subject'] = query.data
    await query.edit_message_text(text=f"📘 Siz tanladingiz: {query.data}\n\n👤 Ismingizni kiriting:")
    return ASK_NAME

async def ask_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text
    await update.message.reply_text(
        "📞 Asosiy telefon raqamingizni tugma orqali yuboring:",
        reply_markup=ReplyKeyboardMarkup(
            [[KeyboardButton("📱 Raqamni yuborish", request_contact=True)]],
            resize_keyboard=True,
            one_time_keyboard=True
        )
    )
    return ASK_PHONE

async def ask_extra_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    if not contact:
        await update.message.reply_text("📲 Iltimos, tugma orqali raqam yuboring.")
        return ASK_PHONE

    context.user_data['phone'] = contact.phone_number
    await update.message.reply_text("📞 Qo‘shimcha telefon raqamingizni kiriting (yoki 'yo‘q'):")
    return ASK_EXTRA_PHONE

async def confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['extra_phone'] = update.message.text
    data = context.user_data

    msg = (
        f"✅ Yangi kursga yozilgan:\n\n"
        f"👤 Ism: {data['name']}\n"
        f"📚 Fan: {data['subject']}\n"
        f"📱 Tel: {data['phone']}\n"
        f"📞 Qo‘shimcha tel: {data['extra_phone']}"
    )

    await update.message.reply_text("✅ Ro'yxatdan o'tdingiz!", reply_markup=ReplyKeyboardRemove())

    for admin in ADMINS:
        await context.bot.send_message(chat_id=admin, text=msg)

    context.user_data.clear()  # ma’lumotlar tozalanadi
    await start(update, context)
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Ro'yxatdan o'tish bekor qilindi.", reply_markup=ReplyKeyboardRemove())
    context.user_data.clear()
    await start(update, context)
    return ConversationHandler.END

# --- Botni ishga tushirish ---
def main():
    app = ApplicationBuilder().token("").build()

    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📘 Kursga yozilish$"), ask_subject)],
        states={
            ASK_SUBJECT: [CallbackQueryHandler(subject_chosen)],
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_phone)],
            ASK_PHONE: [MessageHandler(filters.CONTACT, ask_extra_phone)],
            ASK_EXTRA_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
