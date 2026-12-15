import allure
import pytest

from data import ORDER_DATA
from pages.order_page import SUCCESS_TEXT
from pages.order_page import OrderPage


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

        assert SUCCESS_TEXT in (
            success_text := order_page.get_success_text()
        ), f"Ожидали «{SUCCESS_TEXT}», в модалке: {success_text!r}"
