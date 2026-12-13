from datetime import date, timedelta

import allure
import pytest

from locators.base_page_locators import BasePageLocators
from pages.order_page import OrderPage


def future_date(days):
    return (date.today() + timedelta(days=days)).strftime("%d.%m.%Y")


ORDER_DATA = [
    (
        "кнопка «Заказать» в шапке",
        BasePageLocators.HEADER_ORDER_BUTTON,
        "Иван",
        "Иванов",
        "Москва, ул. Ленина, 1",
        "Черкизовская",
        "89001112233",
        future_date(3),
        "сутки",
        1,
    ),
    (
        "кнопка «Заказать» внизу страницы",
        BasePageLocators.BOTTOM_ORDER_BUTTON,
        "Пётр",
        "Петров",
        "Москва, ул. Тверская, 7",
        "Сокольники",
        "89005556677",
        future_date(5),
        "двое суток",
        2,
    ),
]


@allure.feature("Заказ самоката")
class TestOrderPage:

    @allure.story("Позитивный сценарий заказа")
    @allure.title("Оформление заказа через {entry_name}: {name} {surname}")
    @pytest.mark.parametrize(
        "entry_name, entry_button, name, surname, address, metro, phone, "
        "delivery_date, rent_period, color_index",
        ORDER_DATA,
    )
    def test_make_order(
            self,
            driver,
            entry_name,
            entry_button,
            name,
            surname,
            address,
            metro,
            phone,
            delivery_date,
            rent_period,
            color_index,
    ):
        order_page = OrderPage(driver)
        order_page.click_order_button(entry_button)
        order_page.fill_first_form(name, surname, address, metro, phone)
        order_page.fill_second_form(delivery_date, rent_period, color_index)
        order_page.confirm_order()

        assert "Заказ оформлен" in order_page.get_success_text()
