from playwright.sync_api import sync_playwright
from app.automation.auth_check import get_logged_user


def has_active_session(logger) -> bool:
    logger.log("🔍 Verificando sessão ativa...")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            context = browser.new_context(
                storage_state="storage_state.json"
            )

            page = context.new_page()
            page.goto("https://cre.vtal.com", wait_until="networkidle")

            user = get_logged_user(page)

            browser.close()

            if user:
                logger.log(f"👤 Sessão ativa encontrada: {user}", telegram=True)
                return True

    except Exception as e:
        logger.log(f"⚠️ Erro ao verificar sessão: {e}")

    logger.log("❌ Nenhuma sessão ativa encontrada")
    return False
