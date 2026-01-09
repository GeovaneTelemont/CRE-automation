from playwright.sync_api import sync_playwright
from app.automation.auth_check import get_logged_user


REPORTS_URL = "https://cre.vtal.com/CRE_NEW/RelatorioBase"


def open_reports_page(logger) -> bool:
    logger.log("🌐 Acessando portal CRE...", telegram=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        context = browser.new_context(
            storage_state="storage_state.json",
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1366, "height": 768},
            locale="pt-BR"
        )

        page = context.new_page()

        # 🔑 PASSO 1 — domínio raiz
        page.goto("https://cre.vtal.com", wait_until="domcontentloaded")
        page.wait_for_timeout(3000)

        # 🔑 PASSO 2 — relatório
        page.goto(REPORTS_URL, wait_until="networkidle")

        user_text = get_logged_user(page)

        if not user_text:
            logger.log("❌ Sessão inválida ou expirada", telegram=True)
            browser.close()
            return False

        logger.log(f"👤 Sessão ativa detectada: {user_text}", telegram=True)
        logger.log("📊 Relatório acessado com sucesso")
        input("Pressione Enter para continuar...")

        return True
