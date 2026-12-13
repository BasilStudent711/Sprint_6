import allure
import pytest

from pages.base_page import BasePage
from pages.main_page import MainPage
from pages.order_page import OrderPage


FAQ_DATA = [
    (
        0,
        "Сколько это стоит? И как оплатить?",
        "Сутки — 400 рублей. Оплата курьеру — наличными или картой.",
    ),
    (
        1,
        "Хочу сразу несколько самокатов! Так можно?",
        "Пока что у нас так: один заказ — один самокат. Если хотите покататься "
        "с друзьями, можете просто сделать несколько заказов — один за другим.",
    ),
    (
        2,
        "Как рассчитывается время аренды?",
        "Допустим, вы оформляете заказ на 8 мая. Мы привозим самокат 8 мая в течение дня. "
        "Отсчёт времени аренды начинается с момента, когда вы оплатите заказ курьеру. "
        "Если мы привезли самокат 8 мая в 20:30, суточная аренда закончится 9 мая в 20:30.",
    ),
    (
        3,
        "Можно ли заказать самокат прямо на сегодня?",
        "Только начиная с завтрашнего дня. Но скоро станем расторопнее.",
    ),
    (
        4,
        "Можно ли продлить заказ или вернуть самокат раньше?",
        "Пока что нет! Но если что-то срочное — всегда можно позвонить в поддержку "
        "по красивому номеру 1010.",
    ),
    (
        5,
        "Вы привозите зарядку вместе с самокатом?",
        "Самокат приезжает к вам с полной зарядкой. Этого хватает на восемь суток — "
        "даже если будете кататься без передышек и во сне. Зарядка не понадобится.",
    ),
    (
        6,
        "Можно ли отменить заказ?",
        "Да, пока самокат не привезли. Штрафа не будет, объяснительной записки тоже "
        "не попросим. Все же свои.",
    ),
    (
        7,
        "Я живу за МКАДом, привезёте?",
        "Да, обязательно. Всем самокатов! И Москве, и Московской области.",
    ),
]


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
        url = order_page.wait_for_url_to_be(BasePage.BASE_URL)
        assert url == BasePage.BASE_URL

    @allure.story("Логотипы в шапке")
    @allure.title("Клик по логотипу «Яндекс» открывает Дзен в новом окне")
    def test_yandex_logo_opens_dzen(self, driver):
        main_page = MainPage(driver)
        main_page.click_logo_yandex()
        main_page.switch_to_new_window()
        url = main_page.wait_for_url_contains("dzen")
        assert "dzen" in url
