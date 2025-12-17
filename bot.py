import os
import json
import math
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
AUTHORIZED_USER_ID = 453543682

PROJECT_FILE = "projects.json"
SCHEDULE_FILE = "schedule.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def is_authorized(update: Update):
    return update.effective_user.id == AUTHORIZED_USER_ID


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        return

    projects = load_json(PROJECT_FILE)
    await update.message.reply_text(
        f"🤖 DAILY REVISION BOT\n\n"
        f"✅ Active projects: {len(projects['activated_projects'])}\n"
        f"❌ Deactivated projects: {len(projects['deactivated_projects'])}"
    )


async def tomorrow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        return

    schedule = load_json(SCHEDULE_FILE)
    projects = load_json(PROJECT_FILE)["activated_projects"]

    daily = max(1, math.ceil(len(projects) / 10))
    start_index = schedule.get("day_index", 0)
    planned = projects[start_index : start_index + daily]

    if not planned:
        schedule["day_index"] = 0
        save_json(SCHEDULE_FILE, schedule)
        planned = projects[:daily]

    await update.message.reply_text(
        "📌 Tomorrow's quizzes:\n\n" + "\n".join(planned)
    )


async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        return

    schedule = load_json(SCHEDULE_FILE)
    projects = load_json(PROJECT_FILE)["activated_projects"]
    daily = max(1, math.ceil(len(projects) / 10))

    schedule["day_index"] = schedule.get("day_index", 0) + daily
    save_json(SCHEDULE_FILE, schedule)

    await update.message.reply_text("✅ Day marked as completed.")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tomorrow", tomorrow))
    app.add_handler(CommandHandler("done", done))

    app.run_polling()


if __name__ == "__main__":
    main()
