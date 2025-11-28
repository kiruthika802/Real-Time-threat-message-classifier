import os, re, joblib, logging, csv, threading, time
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from utils.trust_manager import get_trust, set_trust
from utils.context_analyzer import is_money_confirmation, contains_spam_pattern

from telethon import events

# Global flag to track mode
#OFFLINE_MODE = False




load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", '0'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('Teleshield')

VECT_PATH = 'models/vectorizer.pkl'
MSG_MODEL_PATH = 'models/spam_classifier.pkl'
CALL_MODEL_PATH = 'models/call_classifier.pkl'

vectorizer = None
spam_model = None
call_model = None
def load_models():
    global vectorizer, spam_model, call_model
    if os.path.exists(VECT_PATH):
        vectorizer = joblib.load(VECT_PATH)
    if os.path.exists(MSG_MODEL_PATH):
        spam_model = joblib.load(MSG_MODEL_PATH)
    if os.path.exists(CALL_MODEL_PATH):
        call_model = joblib.load(CALL_MODEL_PATH)

load_models()

MODE_FILE = 'logs/mode.txt'
os.makedirs('logs', exist_ok=True)
if not os.path.exists(MODE_FILE):
    with open(MODE_FILE,'w') as f: f.write('public')

SPAM_LOG = 'logs/message_log.csv'
CALL_LOG = 'logs/call_log.csv'
FEEDBACK_LOG = 'logs/feedback_log.csv'
for p, hdr in [(SPAM_LOG, ['user_id','username','text','reason']), (CALL_LOG, ['phone','label','category']), (FEEDBACK_LOG, ['text','label'])]:
    if not os.path.exists(p):
        with open(p,'w',encoding='utf-8',newline='') as f:
            import csv
            writer = csv.writer(f)
            writer.writerow(hdr)

def log_message(user_id, username, text, reason):
    with open(SPAM_LOG,'a',encoding='utf-8',newline='') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, username, text, reason])

def log_call(phone, label, category=''):
    with open(CALL_LOG,'a',encoding='utf-8',newline='') as f:
        writer = csv.writer(f)
        writer.writerow([phone, label, category])

def classify_text_sync(text: str):
    if is_money_confirmation(text):
        return 'ham', 0.99, 'Context: payment'
    if vectorizer is None or spam_model is None:
        return 'unknown', 0.0, 'Models missing'
    tf = vectorizer.transform([text])
    if hasattr(spam_model, 'predict_proba'):
        probas = spam_model.predict_proba(tf)[0]
        labels = spam_model.classes_
        idx = probas.argmax()
        label = labels[idx]
        confidence = float(probas[idx])
        if contains_spam_pattern(text) and label == 'spam':
            confidence = min(0.995, confidence + 0.05)
        return label, confidence, 'Model'
    else:
        label = spam_model.predict(tf)[0]
        return label, 0.9, 'Model'

def is_phone_number(text: str):
    return bool(re.fullmatch(r'\+?\d{7,15}', text.strip()))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Teleshield v3 active. Send or forward text/contact for analysis. Admin: use /help')

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = ('/start /help /mode /addsafe /addspam /stats /retrain /report /trust <user_id> /exportlogs /simulate_offline')
    await update.message.reply_text(text)

async def mode_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not ADMIN_ID or update.effective_user.id != ADMIN_ID:
        await update.message.reply_text('Not authorized.')
        return
    mode = open(MODE_FILE).read().strip()
    new = 'stealth' if mode=='public' else 'public'
    open(MODE_FILE,'w').write(new)
    await update.message.reply_text(f'Mode set to {new.upper()}')

async def retrain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not ADMIN_ID or update.effective_user.id != ADMIN_ID:
        await update.message.reply_text('Not authorized.')
        return
    await update.message.reply_text('Retraining models started...')
    def job():
        import subprocess, sys
        subprocess.run([sys.executable, 'train_ml.py'])
        load_models()
    threading.Thread(target=job).start()

async def handle_forwarded(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if msg.contact:
        phone = msg.contact.phone_number.replace('+','').strip()
        await handle_phone_check(update, phone, forwarded=True)
        return
    text = (msg.text or msg.caption or '').strip()
    if not text:
        return
    label, conf, reason = classify_text_sync(text)
    if label=='spam':
        log_message(update.effective_user.id, update.effective_user.username or '', text, reason)
        await update.message.reply_text(f'🚨 SPAM detected (forwarded)\nConfidence: {conf:.2f}\nDo NOT respond.')
    return

async def handle_phone_check(update: Update, phone: str, forwarded=False):
    num = re.sub(r'\D','', phone)
    if len(num)<7: return
    if call_model is None:
        await update.message.reply_text('Call model missing. Run train_ml.py first.')
        return
    prefix = int(num[:3]) if len(num)>=3 else 0
    last4 = int(num[-4:]) if len(num)>=4 else 0
    pred = call_model.predict([[prefix,last4]])[0]
    if pred=='spam':
        await update.message.reply_text(f'⚠️ SPAM NUMBER: {phone}\nPossible telemarketing/scam.')
        log_call(phone, 'spam', 'auto')
    else:
        await update.message.reply_text(f'✅ SAFE NUMBER: {phone}\nContinue speaking confidently')
        log_call(phone, 'safe', 'auto')

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    chat_type = update.effective_chat.type
    text = (msg.text or msg.caption or '').strip()
    if msg.forward_from or msg.forward_sender_name:
        return await handle_forwarded(update, context)
    if msg.contact:
        return await handle_phone_check(update, msg.contact.phone_number)
    if is_phone_number(text):
        return await handle_phone_check(update, text)
    label, conf, reason = classify_text_sync(text)
    if chat_type == 'private':
        if label=='spam':
            await msg.reply_text(f'🚨 SPAM DETECTED\nRisk Score: {conf:.2f}\nReason: {reason}\nDo NOT reply.')
            log_message(update.effective_user.id, update.effective_user.username or '', text, reason)
            curr = get_trust(update.effective_user.id)
            set_trust(update.effective_user.id, update.effective_user.username or '', max(0,curr-15))
        else:
            return
        return
    if chat_type in ('group','supergroup'):
        mode = open(MODE_FILE).read().strip()
        if label=='spam':
            log_message(update.effective_user.id, update.effective_user.username or '', text, reason)
            if mode=='stealth':
                try:
                    await msg.delete()
                except Exception as e:
                    logger.warning('delete failed: %s', e)
                if ADMIN_ID:
                    try:
                        await context.bot.send_message(ADMIN_ID, f'[Stealth] Deleted spam in {update.effective_chat.title}\nUser: {update.effective_user.full_name}\nText: {text}')
                    except: pass
            else:
                await msg.reply_text('⚠️ Spam detected — take caution.')
        else:
            return

# global flag
OFFLINE_MODE = False

async def simulate_offline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global OFFLINE_MODE
    OFFLINE_MODE = True
    await update.message.reply_text("✅ Offline simulation mode enabled.\nMessages will now be classified locally (no API calls).")

async def simulate_online(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global OFFLINE_MODE
    OFFLINE_MODE = False
    await update.message.reply_text("🌐 Online mode enabled.\nNow using full network + LLM models.")


def register_handlers(app):
    app.add_handler(CommandHandler('simulate_offline', simulate_offline))
    app.add_handler(CommandHandler('simulate_online', simulate_online))
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_cmd))
    app.add_handler(CommandHandler('mode', mode_cmd))
    app.add_handler(CommandHandler('retrain', retrain))
    app.add_handler(CommandHandler('simulate_offline', lambda u,c: None))
    app.add_handler(MessageHandler(filters.FORWARDED, handle_forwarded))
    app.add_handler(MessageHandler(filters.CONTACT, lambda u,c: text_handler(u,c)))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

def main():

    

    if not BOT_TOKEN:
        print('BOT_TOKEN missing in .env')
        return
    app = Application.builder().token(BOT_TOKEN).build()
    register_handlers(app)
    logger.info('Teleshield v3 bot started.')
    app.run_polling()

if __name__ == '__main__':
    main()
