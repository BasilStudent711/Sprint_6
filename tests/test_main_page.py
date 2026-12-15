import allure
import pytest

from data import FAQ_DATA
from pages.main_page import MainPage
from pages.order_page import OrderPage
from urls import Urls


@allure.feature("Главная страница")
class TestMainPage:

    @allure.story("Раздел «Вопросы о важном»")
    @allure.title("FAQ: {question}")
    @pytest.mark.parametrize("index, question, expected_answer", FAQ_DATA)
    def test_faq_answer(self, driver, index, question, expected_answer):
        main_page = MainPage(driver)
        main_page.click_faq_question(index)
        actual_answer = main_page.get_faq_answer_text(index)
        assert actual_answer == expected_answer, (
            f"Неверный ответ на вопрос №{index} «{question}»"
        )

    @allure.story("Логотипы в шапке")
    @allure.title("Клик по логотипу «Самокат» открывает главную страницу")
    def test_scooter_logo_opens_main_page(self, driver):
        order_page = OrderPage(driver).open_order_page()
        order_page.click_logo_scooter()
        url = order_page.wait_for_url_to_be(Urls.BASE_URL)
        assert url == Urls.BASE_URL

    @allure.story("Логотипы в шапке")
    @allure.title("Клик по логотипу «Яндекс» открывает Дзен в новом окне")
    def test_yandex_logo_opens_dzen(self, driver):
        main_page = MainPage(driver)
        main_page.click_logo_yandex()
        main_page.switch_to_new_window()
        url = main_page.wait_for_url_contains(Urls.DZEN_URL_PART)
        assert Urls.DZEN_URL_PART in url
