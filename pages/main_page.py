import allure
from selenium.webdriver.support import expected_conditions as EC

from locators.main_page_locators import MainPageLocators
from pages.base_page import BasePage
from urls import Urls


class MainPage(BasePage):

    @allure.step("Открыть главную страницу")
    def open(self):
        self.open_url(Urls.BASE_URL)
        self.accept_cookies()
        return self

    @allure.step("Клик по вопросу FAQ №{index}")
    def click_faq_question(self, index):
        self.accept_cookies()
        question = self.wait_for(
            EC.element_to_be_clickable(MainPageLocators.faq_question(index))
        )
        self.scroll_to_element(question)
        self.click_element(question)

    @allure.step("Получить текст ответа FAQ №{index}")
    def get_faq_answer_text(self, index):
        answer = self.wait_for(
            EC.visibility_of_element_located(MainPageLocators.faq_answer(index))
        )
        return self.clean_text(answer)
