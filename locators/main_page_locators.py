from selenium.webdriver.common.by import By


class MainPageLocators:
    FAQ_SECTION = (By.CSS_SELECTOR, "div[class*='Home_FAQ']")

    @staticmethod
    def faq_question(index):
        return By.ID, f"accordion__heading-{index}"

    @staticmethod
    def faq_answer(index):
        return By.ID, f"accordion__panel-{index}"
