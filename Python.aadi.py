import telebot
from telebot import types
import json
import os
import random

# --- CONFIGURATION ---
API_TOKEN = '8727251377:AAEeUa-w0UrgYFlUJhocyB0twzCK-FHQD7Q'
ADMIN_ID = 8400633685
bot = telebot.TeleBot(API_TOKEN)

DB_FILE = 'database.json'

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r') as f:
                data = json.load(f)
                return data
        except: pass
    return {"users": {}, "matches": {"BR": 0, "CS": 0, "LW": 0}, "paid_players": {"BR": [], "CS": [], "LW": []}}

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

db = load_db()

# --- ADMIN PANEL (NEW BUTTONS) ---
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id == ADMIN_ID:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("💰 Add Credit", "✂️ Cut Balance")
        markup.add("📢 Send BR Room", "📢 Send CS Room", "📢 Send LW Room")
        markup.add("🔄 Reset BR", "🔄 Reset CS", "🔄 Reset LW")
        bot.send_message(message.chat.id, "✨ **OWNER PANEL: SELECT ACTION**", reply_markup=markup)

# --- RESET LOGIC (INDIVIDUAL) ---
@bot.message_handler(func=lambda m: m.text in ["🔄 Reset BR", "🔄 Reset CS", "🔄 Reset LW"])
def reset_match_handler(message):
    if message.from_user.id == ADMIN_ID:
        m_type = message.text.split()[1] # BR, CS, or LW
        db["matches"][m_type] = 0
        db["paid_players"][m_type] = []
        save_db(db)
        bot.send_message(ADMIN_ID, f"✅ {m_type} Match data successfully reset!")

# --- SEND ROOM ID LOGIC ---
@bot.message_handler(func=lambda m: m.text in ["📢 Send BR Room", "📢 Send CS Room", "📢 Send LW Room"])
def ask_room(message):
    if message.from_user.id == ADMIN_ID:
        m_type = message.text.split()[1]
        msg = bot.send_message(message.chat.id, f"📝 Enter {m_type} Room ID & Password:\nFormat: `ID Pass`")
        bot.register_next_step_handler(msg, broadcast_room, m_type)

def broadcast_room(message, m_type):
    try:
        rid, rpass = message.text.split()
        players = db["paid_players"].get(m_type, [])
        if not players:
            bot.send_message(ADMIN_ID, f"❌ {m_type} matches mein koi players nahi hain.")
            return

        for p_id in players:
            try:
                bot.send_message(p_id, f"🎮 **{m_type} MATCH READY**\n\n🟢Room ID: `{rid}`\n🟢Pass: `{rpass}`")
            except: pass
        bot.send_message(ADMIN_ID, f"✅ {m_type} Room Details sent to all players!")
    except:
        bot.send_message(ADMIN_ID, "❌ Format error! Use: `ID Password` (Space zaroori hai)")

# --- BALANCE SYSTEM (FIXED) ---
@bot.message_handler(func=lambda m: m.text in ["💰 Add Credit", "✂️ Cut Balance"])
def bal_init(message):
    if message.from_user.id == ADMIN_ID:
        act = "add" if "Add" in message.text else "cut"
        msg = bot.send_message(message.chat.id, "User ID aur Amount dalo (Ex: `8400633685 100`):")
        bot.register_next_step_handler(msg, process_bal, act)

def process_bal(message, act):
    try:
        uid, amt = message.text.split()
        amt = int(amt)
        if uid in db["users"]:
            if act == "add": db["users"][uid]["balance"] += amt
            else: db["users"][uid]["balance"] -= amt
            save_db(db)
            bot.send_message(ADMIN_ID, f"✅ Success! User {uid} ka balance update ho gaya.")
        else: bot.send_message(ADMIN_ID, "❌ User not found.")
    except: bot.send_message(ADMIN_ID, "❌ Format: ID Amount")

# --- USER SIDE ---
@bot.message_handler(commands=['start'])
def start(message):
    u_id = str(message.from_user.id)
    if u_id not in db["users"]:
        db["users"][u_id] = {'phone': 'N/A', 'pass': 'N/A', 'uid': 'N/A', 'balance': 0}
        save_db(db)

    msg = bot.send_message(message.chat.id, "🛑 **LOGIN FF TOURNAMENT** 🛑\n\nFormat: `Mobile Password FFUID` \nEx: 9523998455 pass2580 1234567")
    bot.register_next_step_handler(msg, save_login)

def save_login(message):
    try:
        u_id = str(message.from_user.id)
        p, ps, fuid = message.text.split()
        db["users"][u_id].update({'phone': p, 'pass': ps, 'uid': fuid})
        save_db(db)
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("✅ Verify & Enter Dashboard", callback_data="verify"))
        bot.send_message(message.chat.id, "✅ Login Successful!", reply_markup=markup)
    except:
        msg = bot.send_message(message.chat.id, "❌ Galat format! Mobile Password FFUID bhejein.")
        bot.register_next_step_handler(msg, save_login)

@bot.callback_query_handler(func=lambda call: call.data == "verify")
def dashboard(call):
    u_id = str(call.from_user.id)
    u = db["users"].get(u_id)
    if not u: return

    text = f"""
🔸🔸🔸🔶🔸🔸🔸
welcome ♥️ @{call.from_user.first_name}
MOB : {u['phone']}
PASS : {u['pass']}
BALANCE: {u['balance']} rs
ANDROID: Mobile
STATUS BOT: 🟢 Online
OWNER: @AADI_HACKS

🔸🔸🔸🔶🔸🔸🔸

           🟢MATCH LIST🟢

🛑BR ({db['matches']['BR']}/10)
🛑CS ({db['matches']['CS']}/4)
🛑LW ({db['matches']['LW']}/1)

            🛑 MATCH PRICE🛑

💵BR: 20rs
💵CS: 30rs
💵LW: 50rs

                🏆 Winner:
🏆BR 80 | 🏆CS 100 | 🏆 LW 80

 🪙Wallet: {u['balance']} rs
🏧 BUY COIN: @AADI_HACKS

💠24/7support:@Aadi_hacks
    """
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(types.InlineKeyboardButton("Join BR", callback_data="join_BR"),
               types.InlineKeyboardButton("Join CS", callback_data="join_CS"),
               types.InlineKeyboardButton("Join LW", callback_data="join_LW"))
    markup.add(types.InlineKeyboardButton("🏆 Leaderboard", callback_data="lb"),
               types.InlineKeyboardButton("💰 Withdrawal", callback_data="wd"))

    # Trying to send photo
    try:
        photos = bot.get_user_profile_photos(call.from_user.id)
        if photos.total_count > 0:
            photo_id = photos.photos[0][-1].file_id
            bot.delete_message(call.message.chat.id, call.message.message_id)
            bot.send_photo(call.message.chat.id, photo_id, caption=text, reply_markup=markup)
        else:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)
    except:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "lb")
def leaderboard(call):
    sorted_users = sorted(db["users"].items(), key=lambda x: x[1]['balance'], reverse=True)[:10]
    lb_text = "               🟢 **LEADERBOARD** 🛑\n\nRANK 🏆                    Name 🏆\n"
    for i, (uid, data) in enumerate(sorted_users, 1):
        lb_text += f"{i}. 🎖️ User_{uid[-4:]} - {data['balance']}rs\n"
    bot.send_message(call.message.chat.id, lb_text)

@bot.callback_query_handler(func=lambda call: call.data.startswith("join_"))
def join_match(call):
    m_type = call.data.split("_")[1]
    u_id = str(call.from_user.id)
    prices = {"BR": 20, "CS": 30, "LW": 50}
    price = prices[m_type]

    if db["users"][u_id]["balance"] < price:
        bot.answer_callback_query(call.id, f"❌ Please add {price}rs to join!", show_alert=True)
        return

    if u_id not in db["paid_players"][m_type]:
        db["users"][u_id]["balance"] -= price
        db["matches"][m_type] += 1
        db["paid_players"][m_type].append(u_id)
        save_db(db)
        bot.answer_callback_query(call.id, f"✅ Joined {m_type} Match!", show_alert=True)
        dashboard(call)
    else:
        bot.answer_callback_query(call.id, "❌ Already joined!", show_alert=True)

bot.infinity_polling()
