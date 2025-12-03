from telegram import Update, ReplyKeyboardMarkup 
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters 
 
# Start komandasi 
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE): 
    keyboard = [ 
        ["📚 Kurslar", "📆 Jadval"], 
        ["📍 Manzil", "📞 Bog'lanish"], 
        ["💸 Narxlar va tolov"] 
    ] 
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True) 
 
    await update.message.reply_text( 
        text='"IMKON EDU" o‘quv markazining rasmiy botiga xush kelibsiz.', 
        reply_markup=reply_markup 
    ) 
 
# Tugmalarga ishlov beruvchi funksiya 
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE): 
    text = update.message.text 
 
    if text == "📚 Kurslar": 
        await update.message.reply_text("Bizda mavjud kurslar:\n- Ingliz tili\n- Rus tili\n- Matematika\n- Fizika\n- IELTS") 
 
    elif text == "📆 Jadval": 
        await update.message.reply_text("Darslar jadvali:\n🕐 Ingliz tili: Dushanba-Chorshanba-Juma, 15:00\n🕐 Matematika: Seshanba-Payshanba, 16:00") 
 
    elif text == "📍 Manzil": 
        await update.message.reply_text("Bizning manzil:\n📍 Toshkent shahri, Chilonzor, 9-mavze\nGoogle Maps: https://maps.google.com/...") 
 
    elif text == "📞 Bog'lanish": 
        await update.message.reply_text("Biz bilan bog‘laning:\n📱 Tel: +998 90 123 45 67\n📸 Instagram: @imkon_edu\n💬 Telegram: @imkonedu_admin") 
 
    elif text == "💸 Narxlar va tolov": 
        await update.message.reply_text("Kurs narxlari:\n- Ingliz tili: 300,000 so'm/oy\n- Matematika: 250,000 so'm/oy\n💳 To‘lov: Naqd, Click, Payme") 
 
    else: 
        await update.message.reply_text("Iltimos, menyudan tugmalardan birini tanlang.") 
 
# Botni ishga tushirish 
if __name__ == '__main__': 
    app = ApplicationBuilder().token("7306785881:AAG89hq8rsYB_-6ewdqVGqzwe7AMDPV70bc").build() 
 
    app.add_handler(CommandHandler("start", start)) 
    app.add_handler(MessageHandler(filters.TEXT, handle_message)) 
 
    print("Bot ishga tushdi...") 
    app.run_polling()