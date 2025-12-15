import os
import threading
import requests
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# ==========================================
# 🛑 مفاتيحك (تأكد من نسخها كاملة)
# ==========================================
# مفتاح جوجل
GOOGLE_API_KEY = "AIzaSyCAEs9fdbk7X6XVhnGLfpNX-WvpdUwpEGo"
# توكن تيليجرام
TELEGRAM_BOT_TOKEN = "8574416672:AAEt3aOJBv99stk1cOx8rsQ4WCLBXW3Hbsk"

# ==========================================
# 1. سيرفر ويب بسيط (مهم جداً في Replit)
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "I am alive! 🚀"

def run_http():
    # Replit يحتاج هذا المنفذ ليعمل
    app.run(host='0.0.0.0', port=8080)

# ==========================================
# 2. كود البوت والذكاء الاصطناعي
# ==========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="هلا! أنا شغال الآن على حسابك الجديد في Replit ⚡"
    )

def ask_gemini(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GOOGLE_API_KEY}"
    headers = {'Content-Type': 'application/json'}
    data = {"contents": [{"parts": [{"text": text}]}]}
    
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            return "حدث خطأ أثناء الاتصال بجوجل."
    except Exception as e:
        return f"خطأ: {e}"

async def chat_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    chat_id = update.effective_chat.id
    
    # يكتب...
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    
    # الرد
    reply = ask_gemini(user_text)
    
    await context.bot.send_message(chat_id=chat_id, text=reply)

# ==========================================
# 3. التشغيل
# ==========================================
if __name__ == '__main__':
    # تشغيل السيرفر في الخلفية
    threading.Thread(target=run_http).start()
    
    # تشغيل البوت
    print("جاري تشغيل البوت...")
    try:
        application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
        
        start_handler = CommandHandler('start', start)
        msg_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), chat_gemini)
        
        application.add_handler(start_handler)
        application.add_handler(msg_handler)
        
        print("✅ تم التشغيل بنجاح!")
        application.run_polling()
    except Exception as e:
        print(f"❌ خطأ: {e}")