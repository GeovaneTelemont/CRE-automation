from playwright.sync_api import sync_playwright, TimeoutError

LOGIN_URL = (
    "https://login.vtal.com/nidp/app/login?id=VtalCorpPwdLessId&sid=0&option=credential&sid=0&target=https%3A%2F%2Fcre.vtal.com%2F"
)

ERROR_XPATH = 'xpath=//*[@id="messages"]/div'


def login_vtal(config, logger):
    solicitacoes = 0
    MAX_SOLICITACOES = 3

    while solicitacoes < MAX_SOLICITACOES:
        solicitacoes += 1

        logger.log(
            f"🔐 Aguardando OTP ({solicitacoes}/{MAX_SOLICITACOES})",
            telegram=True
        )

        otp = logger.telegram_bot.wait_for_otp(timeout_seconds=120)

        # ❌ NÃO RECEBEU OTP
        if not otp:
            logger.log("⏳ Nenhum OTP recebido", telegram=True)
            logger.log("🔁 Reenviando solicitação de OTP", telegram=True)
            continue

        logger.log(f"✅ OTP recebido: {otp}")

        senha_completa = f'{config["vtal"]["password"]}{otp}'

        logger.log("🌐 Abrindo página de login da V.tal")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()

            page.goto(LOGIN_URL, wait_until="domcontentloaded")

            logger.log("✍️ Preenchendo usuário")
            page.wait_for_selector('#inputMatricula')
            page.type('#inputMatricula', config["vtal"]["user"], delay=50)

            logger.log("✍️ Preenchendo senha + OTP")
            page.wait_for_selector('input[type="password"]')
            page.type('input[type="password"]', senha_completa, delay=50)

            logger.log("🚀 Enviando formulário de login")
            page.click('button[type="submit"]')

            try:
                page.wait_for_selector(ERROR_XPATH, timeout=5000)

                erro = page.text_content(ERROR_XPATH)
                logger.log(
                    f"❌ Falha no login: {erro.strip()}",
                    telegram=True
                )

                browser.close()
                continue  # 🔁 pede novo OTP

            except TimeoutError:
                context.storage_state(path="storage_state.json")

                logger.log(
                    "✅ Login realizado com sucesso",
                    telegram=True
                )

                browser.close()
                return True

    # ❌ FALHA TOTAL
    logger.log(
        "❌ Não foi possível obter OTP válido após 3 tentativas",
        telegram=True
    )
    return False
