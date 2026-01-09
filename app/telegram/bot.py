import requests
import time
import re


class TelegramOTPBot:
    def __init__(self, bot_token: str, chat_id: int):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self.last_update = None

        # 🔥 LIMPA MENSAGENS ANTIGAS AO INICIAR
        self._flush_old_updates()

    def _flush_old_updates(self):
        resp = requests.get(
            f"{self.base_url}/getUpdates",
            timeout=10
        ).json()

        results = resp.get("result", [])
        if results:
            self.last_update = results[-1]["update_id"] + 1

    def send_message(self, text: str):
        requests.post(
            f"{self.base_url}/sendMessage",
            json={"chat_id": self.chat_id, "text": text}
        )

    def wait_for_otp(self, timeout_seconds=120) -> str | None:
        """
        Aguarda OTP NOVO.
        Ignora mensagens antigas.
        """
        start_time = time.time()

        while time.time() - start_time < timeout_seconds:
            resp = requests.get(
                f"{self.base_url}/getUpdates",
                params={"offset": self.last_update},
                timeout=10
            ).json()

            for result in resp.get("result", []):
                self.last_update = result["update_id"] + 1
                msg = result.get("message", {})

                # 🔒 Garante que é do chat correto
                if msg.get("chat", {}).get("id") != self.chat_id:
                    continue

                text = msg.get("text", "").strip()

                # 🔐 SOMENTE 6 DÍGITOS
                if re.fullmatch(r"\d{6}", text):
                    self.send_message("⏳ OTP recebido.")
                    return text

            time.sleep(3)

        return None
