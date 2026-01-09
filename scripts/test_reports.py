from app.automation.reports import open_reports_page


class DummyLogger:
    def log(self, message, telegram=False):
        print(message)


logger = DummyLogger()

open_reports_page(logger)
