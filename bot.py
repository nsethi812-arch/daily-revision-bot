import json
import math
from telegram.ext import Updater, CommandHandler

BOT_TOKEN = "8213068492:AAGCjtoGhKE024JswVQlIUKTVcgPkAMYi3Y"
PROJECT_FILE = "projects.json"
SCHEDULE_FILE = "schedule.json"

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def get_active_projects():
    return load_json(PROJECT_FILE)["activated_projects"]

def get_daily_quiz_count():
    n = len(get_active_projects())
    return max(1, math.ceil(n / 10))

def build_queue():
    projects = get_active_projects()
    schedule = load_json(SCHEDULE_FILE)
    schedule["queue"] = projects.copy()
    schedule["day_index"] = 0
    save_json(SCHEDULE_FILE, schedule)

def plan_tomorrow():
    schedule = load_json(SCHEDULE_FILE)
    queue = schedule["queue"]
    idx = schedule["day_index"]

    daily = get_daily_quiz_count()
    planned = queue[idx:idx + daily]

    return planned

def advance_day():
    schedule = load_json(SCHEDULE_FILE)
    schedule["day_index"] += get_daily_quiz_count()
    save_json(SCHEDULE_FILE, schedule)

def start(update, context):
    build_queue()
    update.message.reply_text(
        "📅 Scheduling engine initialized.\n\n"
        f"Active projects: {len(get_active_projects())}\n"
        f"Daily quizzes: {get_daily_quiz_count()}"
    )

def tomorrow(update, context):
    planned = plan_tomorrow()
    if not planned:
        update.message.reply_text("No projects left. Rebuilding cycle.")
        build_queue()
        planned = plan_tomorrow()

    msg = "📌 Tomorrow's Planned Quizzes:\n\n" + "\n".join(planned)
    update.message.reply_text(msg)

def confirm_day(update, context):
    advance_day()
    update.message.reply_text("✅ Day completed. Schedule advanced.")

def main():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("tomorrow", tomorrow))
    dp.add_handler(CommandHandler("done", confirm_day))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
