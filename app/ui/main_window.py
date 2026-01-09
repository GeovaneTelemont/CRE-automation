from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QFormLayout, QMessageBox,
    QTextEdit, QGroupBox
)
from PyQt6.QtCore import QDateTime
from app.config.settings import load_settings, save_settings
from app.ui.login_worker import LoginWorker


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("V.tal Automation")
        self.resize(560, 520)

        self.settings = load_settings()
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)

        # ================= CONFIGURAÇÕES =================
        config_group = QGroupBox("🔧 Configurações")
        config_layout = QFormLayout()

        self.user = QLineEdit(self.settings.get("vtal", {}).get("user", ""))
        self.password = QLineEdit(self.settings.get("vtal", {}).get("password", ""))
        self.password.setEchoMode(QLineEdit.EchoMode.Password)

        self.bot_token = QLineEdit(self.settings.get("telegram", {}).get("bot_token", ""))
        self.chat_id = QLineEdit(str(self.settings.get("telegram", {}).get("chat_id", "")))

        config_layout.addRow("Usuário V.tal:", self.user)
        config_layout.addRow("Senha Base:", self.password)
        config_layout.addRow("Bot Token:", self.bot_token)
        config_layout.addRow("Chat ID:", self.chat_id)

        self.btn_save = QPushButton("💾 Salvar Configurações")
        self.btn_save.clicked.connect(self.save)

        config_layout.addRow(self.btn_save)
        config_group.setLayout(config_layout)

        # ================= AÇÕES =================
        action_group = QGroupBox("🚀 Ações")
        action_layout = QVBoxLayout()

        self.btn_login = QPushButton("Iniciar Login")
        self.btn_login.clicked.connect(self.start_login)

        self.status = QLabel("Status: Aguardando ação")

        action_layout.addWidget(self.btn_login)
        action_layout.addWidget(self.status)
        action_group.setLayout(action_layout)

        # ================= LOGS =================
        log_group = QGroupBox("📜 Logs")
        log_layout = QVBoxLayout()

        self.btn_clear_log = QPushButton("🧹 Limpar Log")
        self.btn_clear_log.clicked.connect(self.clear_log)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlaceholderText("Logs de execução...")
        self.log_view.setMinimumHeight(180)

        log_layout.addWidget(self.btn_clear_log)
        log_layout.addWidget(self.log_view)
        log_group.setLayout(log_layout)

        # ================= ADD AO LAYOUT PRINCIPAL =================
        main_layout.addWidget(config_group)
        main_layout.addWidget(action_group)
        main_layout.addWidget(log_group)

    # ================= FUNÇÕES =================
    def add_log(self, message: str):
        timestamp = QDateTime.currentDateTime().toString("HH:mm:ss")
        self.log_view.append(f"[{timestamp}] {message}")

    def save(self):
        data = {
            "vtal": {
                "user": self.user.text(),
                "password": self.password.text()
            },
            "telegram": {
                "bot_token": self.bot_token.text(),
                "chat_id": int(self.chat_id.text())
            }
        }
        save_settings(data)
        QMessageBox.information(self, "Sucesso", "Configurações salvas!")

    def start_login(self):
        self.btn_login.setEnabled(False)
        self.log_view.clear()
        self.add_log("🚀 Iniciando processo de login")

        config = load_settings()

        self.worker = LoginWorker(config)
        self.worker.log.connect(self.add_log)
        self.worker.finished.connect(self.login_finished)
        self.worker.start()

    def login_finished(self, success: bool):
        self.btn_login.setEnabled(True)

        if success:
            self.status.setText("✅ Logado e na página de relatórios")
            QMessageBox.information(
                self,
                "OK",
                "Login realizado e relatórios acessados com sucesso!"
            )
        else:
            self.status.setText("❌ Falha no login ou acesso aos relatórios")
            QMessageBox.warning(self, "Erro", "Falha no processo")


    def clear_log(self):
        self.log_view.clear()
        self.add_log("🧹 Log limpo pelo usuário")
