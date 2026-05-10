import os
from dotenv import load_dotenv, find_dotenv

from predict import is_value_bet
from database import get_connection




load_dotenv(find_dotenv())

from typing import Final
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from odds import store_daily_odds

from config import My_Api
from database import save_fixture, save_prediction, get_top_predictions, already_predicted, get_odds, odds_exist_today, get_team_stats, save_team_stats
from api import fetch_fixtures, fetch_team_stats, fetch_odds
from predict import predict_match
from telegram_bot import send_predictions

#my api key to the api-football
API_KEY = os.getenv("API_KEY")

TOKEN: Final = os.getenv("BOT_TOKEN")
BOT_USERNAME: Final = "KhanyileTechBot"

if not TOKEN:
    raise RuntimeError(
        "BOT_TOKEN is missing. Create a .env file with BOT_TOKEN=<your bot token> "
        "or set BOT_TOKEN in your environment before running the bot."
    )



TOP_LEAGUES = [
    39,   # EPL
    140,  # La Liga
    78,   # Bundesliga
    135,  # Serie A
    61,   # Ligue 1
    40,   # Championship
    41,   # League One
    88,   # Eredivisie
    141,  # La Liga 2
    253,  # MLS
    288   # PSL (South Africa)
]

TIER_3 = [41, 141, 253, 288]

# ---------------- COMMANDS ---------------- #

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello 👋 I’m KhanyileTechBot.\n\n"
        "I can help you with:\n"
        "1️⃣ Trading services\n"
        "2️⃣ Sports betting insights\n\n"
        "Type /help to see what I can do or choose an option above."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ Help Menu\n\n"
        "1️⃣ Trading Services – Coming soon\n"
        "2️⃣ Sports Betting – Data-driven insights\n\n"
        "▶ /start – Welcome\n"
        "▶ /help – Help menu\n"
        "▶ /contact – Contact details\n\n"
        "⚠️ Not financial advice."
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "After payment, contact:\n"
        "+27 76 123 4567\n"
        "support@khanyiletech.com"
    )


# ---------------- RESPONSE HANDLER ---------------- #

def handle_response(text: str) -> str:
    processed_text = text.lower()

    # ---------------- SPORTS BETTING ---------------- #
    if (
        processed_text.strip() == "2"
        or "betting" in processed_text
        or "sport" in processed_text
        or "sports" in processed_text
    ):
        return (
            "⚽📊 Sports Betting Insights\n\n"
            "You're in the right place.\n\n"
            "We use an EA (automated analysis system) that fetches daily match data, "
            "analyzes team form, stats, and value odds, then highlights the best betting "
            "options for the day.\n\n"
            "The goal is simple: smarter decisions, controlled risk, and long-term consistency.\n\n"
            "🔒 Access is through a private group where daily picks and updates are shared.\n"
            "💳 Entry fee: R250 / $15 (limited time)\n\n"
            "To join:\n"
            "1️⃣ Make a wire transfer\n"
            "2️⃣ Send proof of payment here\n"
            "3️⃣ You'll be added to the private group\n\n"
            "For further enquiries contact us via /contact information\n\n"
            "If you're serious about disciplined, data-driven betting, this is for you."
        )

    # ---------------- TRADING ---------------- #
    if (
        processed_text.strip() == "1"
        or "trading" in processed_text
        or "trading services" in processed_text
    ):
        return (
            "📈 Trading Services — Coming Soon\n\n"
            "Thanks for your interest! This part of the system is still being built and tested.\n\n"
            "We’re working on tools focused on smart automation, risk management, and data-driven trading decisions.\n\n"
            "To stay updated when this goes live, follow Zipho Khanyile:\n"
            "📸 Instagram: @ziphokhanyile\n"
            "💼 LinkedIn: Zipho Khanyile\n\n"
            "You’ll be the first to know when trading features are released.\n\n"
            "Type /start anytime to return to the main menu."
        )

    # ---------------- FALLBACK ---------------- #
    return (
        "🤖 I didn’t quite understand that.\n\n"
        "Here’s what you can do:\n"
        "1️⃣ Type 1 for Trading Services (coming soon)\n"
        "2️⃣ Type 2 for Sports Betting insights\n\n"
        "Or use these commands:\n"
        "▶ /start – Welcome message\n"
        "▶ /help – Help menu\n"
        "▶ /contact – Contact details\n\n"
        "I’m still learning — thanks for your patience 😊"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    chat_type = update.message.chat.type

    #  GROUP CONTROL 
    if chat_type in ["group", "supergroup"]:
        bot_username = f"@{context.bot.username}"

        # Ignore if bot not tagged
        if bot_username.lower() not in text.lower():
            return

        # Remove tag before processing
        text = text.replace(bot_username, "").strip()

    #  NORMAL RESPONSE 
    response = handle_response(text)
    await update.message.reply_text(response)


async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f'Error: {context.error}')



# ---------------- PIPELINE ---------------- #
def run_pipeline():
    print("⚙️ Running prediction pipeline...")

    conn = get_connection()

    predictions = []

    try:
        fixtures = fetch_fixtures()
        print(f"📊 Fixtures fetched: {len(fixtures)}")

        for i, match in enumerate(fixtures):

            league_id = match["league"]["id"]

            # FILTER LEAGUES
            if league_id not in TOP_LEAGUES:
                continue

            home = match["teams"]["home"]["name"]
            away = match["teams"]["away"]["name"]

            if i % 10 == 0:
                print(f"⏳ {home} vs {away}")

            save_fixture(conn, match)

            # ---------------- PREDICT ---------------- #
            pred = predict_match(conn, match)

            if not pred:
                continue

            # FILTER LOW CONFIDENCE
            if pred["confidence"] < 60:
                continue

            # EXTRA FILTER FOR WEAKER LEAGUES
            if league_id in TIER_3 and pred["confidence"] < 65:
                continue

            # SAVE TO DB (optional: adapt schema later)
            save_prediction(
                conn,
                match["fixture"]["id"],
                pred["winner"],
                pred["confidence"]
            )

            predictions.append(pred)

        print("✅ Pipeline finished")

        # SORT BY CONFIDENCE
        predictions = sorted(predictions, key=lambda x: x["confidence"], reverse=True)

        # TAKE TOP 15
        return predictions[:15]

    finally:
        conn.close()

        
# ---------------- STARTUP TASK ---------------- #

async def post_init(application):
    print("🚀 Bot started. Running pipeline...")

    try:
        top15 = run_pipeline()

        for p in top15:
            print("final output:", p)

        # Send predictions to Telegram group
        await send_predictions(application.bot, top15)

        print("✅ Predictions sent")

    except Exception as e:
        print(f"❌ Pipeline error: {e}")


# ---------------- MAIN ---------------- #

if __name__ == '__main__':
    print("Starting bot...")

    app = ApplicationBuilder().token(TOKEN).build()

    # Attach startup pipeline
    app.post_init = post_init

    # Commands
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("contact", contact_command))

    # Messages 
    app.add_handler(MessageHandler(filters.TEXT, handle_message))

    # Errors
    app.add_error_handler(error)

    print("Bot running...")
    app.run_polling(poll_interval=3)