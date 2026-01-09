# app/utils/logger.py

class AppLogger:
    def __init__(self, qt_log_callback=None, telegram_bot=None):
        self.qt_log_callback = qt_log_callback
        self.telegram_bot = telegram_bot

    def log(self, message: str, telegram: bool = False):
        # 🔹 Log no Qt
        if self.qt_log_callback:
            self.qt_log_callback(message)

        # 🔹 Log no Telegram
        if telegram and self.telegram_bot:
            self.telegram_bot.send_message(message)
