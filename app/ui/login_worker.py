from PyQt6.QtCore import QThread, pyqtSignal
from app.automation.login import login_vtal
from app.automation.reports import open_reports_page
from app.automation.session_check import has_active_session
from app.telegram.bot import TelegramOTPBot
from app.utils.logger import AppLogger


class LoginWorker(QThread):
    log = pyqtSignal(str)
    finished = pyqtSignal(bool)

    def __init__(self, config):
        super().__init__()
        self.config = config

    def run(self):
        bot = TelegramOTPBot(
            bot_token=self.config["telegram"]["bot_token"],
            chat_id=self.config["telegram"]["chat_id"]
        )

        logger = AppLogger(
            qt_log_callback=self.log.emit,
            telegram_bot=bot
        )

        logger.log("🚀 Iniciando processo", telegram=True)

        # 1️⃣ Verifica sessão ativa
        if has_active_session(logger):
            logger.log("✅ Sessão ativa — login não necessário", telegram=True)
        else:
            logger.log("🔐 Nenhuma sessão ativa — iniciando login", telegram=True)

            if not login_vtal(self.config, logger):
                self.finished.emit(False)
                return

        # 2️⃣ Entra nos relatórios
        logger.log("📊 Acessando relatórios...", telegram=True)

        success = open_reports_page(logger)
        self.finished.emit(success)
