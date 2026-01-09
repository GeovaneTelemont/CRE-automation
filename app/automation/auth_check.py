from playwright.sync_api import TimeoutError

USER_XPATH = "/html/body/div[2]/div/div/div/div[1]/div[4]/div/label[1]"


def get_logged_user(page) -> str | None:
    try:
        page.wait_for_selector(
            f"xpath={USER_XPATH}",
            timeout=8000
        )
        return page.locator(f"xpath={USER_XPATH}").inner_text().strip()
    except TimeoutError:
        return None
