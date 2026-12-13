import allure
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support import expected_conditions as EC

from locators.main_page_locators import MainPageLocators
from pages.base_page import BasePage


class MainPage(BasePage):

    @allure.step("Открыть главную страницу")
    def open(self):
        self.driver.get(self.BASE_URL)
        self.accept_cookies()
        return self

    @allure.step("Клик по вопросу FAQ №{index}")
    def click_faq_question(self, index):
        self.accept_cookies()
        question = self.wait.until(
            EC.element_to_be_clickable(MainPageLocators.faq_question(index))
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", question
        )
        try:
            question.click()
        except WebDriverException:
            self.driver.execute_script("arguments[0].click();", question)

    @allure.step("Получить текст ответа FAQ №{index}")
    def get_faq_answer_text(self, index):
        answer = self.wait.until(
            EC.visibility_of_element_located(MainPageLocators.faq_answer(index))
        )
        return answer.text.strip()
