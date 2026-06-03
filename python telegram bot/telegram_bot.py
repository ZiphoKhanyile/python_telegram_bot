from telegram import Bot
import os
from dotenv import load_dotenv
from api import extract_odds, fetch_odds


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = os.getenv("GROUP_ID")

if not GROUP_ID:
    raise RuntimeError(
        "GROUP_ID is missing. Create a .env file with GROUP_ID=<your chat/group id> "
        "or set GROUP_ID in your environment before running the bot."
    )

async def send_predictions(bot, predictions):
    if not predictions:
        await bot.send_message(chat_id=GROUP_ID, text="⚠️ No strong predictions available today.")
        return

    msg = f"🔥 Top {len(predictions)} Predictions Today:\n\n"

    for i, pred in enumerate(predictions, 1):
        if not pred:
            continue

        msg += f"{i}. ⚽ {pred['home']} vs {pred['away']}\n"
        msg += f"   🎯 Pick: {pred['winner']}\n"
        msg += f"   📊 Confidence: {pred['confidence']}%\n"

        # OVER 1.5 SECTION
        over = pred.get("over_1_5")

        if over and over["pick"]:
         msg += f"   🔥 Alt Bet: {over['pick']}\n"
         msg += f"   📈 Confidence: {over['confidence']}%\n"

        # Reasons block (clean + safe)
        reasons = pred.get("reasons", [])
        if reasons:
            msg += "   📌 Reason:\n"
            for r in reasons:
                msg += f"      • {r}\n"

        msg += "\n"

    # Optional footer (adds trust + branding)
    msg += "⚠️ Play responsibly. Not financial advice.\n"
    msg += "📈 Powered by KhanyileTech EA"

    await bot.send_message(chat_id=GROUP_ID, text=msg)