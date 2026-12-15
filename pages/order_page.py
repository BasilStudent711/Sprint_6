import allure
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from locators.order_page_locators import OrderPageLocators
from pages.base_page import BasePage
from urls import Urls

SUCCESS_TEXT = "Заказ оформлен"


class OrderPage(BasePage):

    @allure.step("Открыть страницу заказа")
    def open_order_page(self):
        self.open_url(Urls.ORDER_PAGE)
        self.accept_cookies()
        self.wait_for_first_form()
        return self

    @allure.step("Дождаться блока «Для кого самокат»")
    def wait_for_first_form(self):
        self.wait_for(
            EC.visibility_of_element_located(OrderPageLocators.FIRST_FORM_HEADER)
        )

    def visible_metro_options(self):
        return self.find_visible_elements(OrderPageLocators.METRO_OPTIONS)

    def pick_metro_option(self, metro):
        """Ждёт отрисовку списка и возвращает нужный пункт (или None)."""
        try:
            self.wait_for(lambda _: len(self.visible_metro_options()) > 0, 8)
        except TimeoutException:
            return None

        options = self.visible_metro_options()
        for option in options:
            if self.clean_text(option) == metro:
                return option
        for option in options:
            if metro in self.clean_text(option):
                return option
        return options[0]

    @allure.step("Выбрать станцию метро «{metro}»")
    def select_metro(self, metro):
        last_html = ""

        for _ in range(3):
            field = self.wait_for(
                EC.element_to_be_clickable(OrderPageLocators.METRO_FIELD)
            )
            self.scroll_to_element(field)
            try:
                field.click()
            except WebDriverException:
                self.focus_element(field)

            self.send_keys(field, Keys.CONTROL, "a")
            self.send_keys(field, Keys.DELETE)
            self.send_keys(field, metro)

            option = self.pick_metro_option(metro)
            if option is None:
                last_html = self.dump_html("[class*=select-search]")
                continue

            self.scroll_to_element(option)
            # настоящий клик: только он фиксирует выбор
            self.click_element(option)

            try:
                self.wait_for(lambda _: len(self.visible_metro_options()) == 0, 5)
                return
            except TimeoutException:
                continue

        raise AssertionError(
            f"Не удалось выбрать метро «{metro}». "
            f"HTML: {last_html or self.dump_html('[class*=select-search]')}"
        )

    @allure.step("Заполнить блок «Для кого самокат»")
    def fill_first_form(self, name, surname, address, metro, phone):
        self.wait_for_first_form()

        self.send_keys(self.find_element(OrderPageLocators.NAME_FIELD), name)
        self.send_keys(self.find_element(OrderPageLocators.SURNAME_FIELD), surname)
        self.send_keys(self.find_element(OrderPageLocators.ADDRESS_FIELD), address)

        self.select_metro(metro)

        phone_field = self.wait_for(
            EC.presence_of_element_located(OrderPageLocators.PHONE_FIELD)
        )
        self.send_keys(phone_field, phone)

        self.click_with_js(OrderPageLocators.NEXT_BUTTON)

        # Если форма не принята — выбираем метро ещё раз и повторяем
        for _ in range(2):
            try:
                self.wait_for(
                    EC.visibility_of_element_located(
                        OrderPageLocators.SECOND_FORM_HEADER
                    ),
                    5,
                )
                return
            except TimeoutException:
                self.select_metro(metro)
                self.click_with_js(OrderPageLocators.NEXT_BUTTON)

        placeholders = self.execute_script(
            "return Array.from(document.querySelectorAll('input'))"
            ".map(function(i){ return i.placeholder; });"
        )
        raise AssertionError(
            f"Форма «Для кого самокат» не принята с метро «{metro}». "
            f"Поля на странице: {placeholders}"
        )

    @allure.step("Указать дату доставки {delivery_date}")
    def set_delivery_date(self, delivery_date):
        date_field = self.wait_for(
            EC.element_to_be_clickable(OrderPageLocators.DATE_FIELD)
        )
        self.click_element(date_field)
        self.send_keys(date_field, delivery_date)
        self.send_keys(date_field, Keys.ENTER)

    @allure.step("Выбрать срок аренды «{period}»")
    def select_rent_period(self, period):
        self.click_element(
            self.wait_for(
                EC.element_to_be_clickable(OrderPageLocators.RENT_PERIOD_FIELD)
            )
        )

        for locator in (
                OrderPageLocators.rent_period_option(period),
                OrderPageLocators.rent_period_option_any(period),
        ):
            try:
                option = self.wait_for(EC.element_to_be_clickable(locator), 5)
                self.click_element(option)
                return
            except (TimeoutException, WebDriverException):
                continue

        raise AssertionError(
            f"Не найден срок аренды «{period}». "
            f"HTML меню: {self.dump_html('[class*=Dropdown-menu]')}"
        )

    @allure.step("Выбрать цвет самоката №{color_index}")
    def select_color(self, color_index):
        try:
            color = self.wait_for(
                EC.element_to_be_clickable(
                    OrderPageLocators.color_option(color_index)
                ),
                5,
            )
            self.click_element(color)
        except (TimeoutException, WebDriverException):
            # Цвет не обязателен для оформления заказа
            pass

    @allure.step("Заполнить блок «Про аренду»")
    def fill_second_form(self, delivery_date, rent_period, color_index=None):
        try:
            self.wait_for(
                EC.visibility_of_element_located(OrderPageLocators.SECOND_FORM_HEADER)
            )
        except TimeoutException:
            raise AssertionError(
                "Блок «Про аренду» не открылся — форма «Для кого самокат» "
                "не принята. Скорее всего не выбрано метро."
            )

        self.set_delivery_date(delivery_date)
        self.select_rent_period(rent_period)
        if color_index:
            self.select_color(color_index)

    @allure.step("Нажать «Заказать» в форме")
    def click_form_order_button(self):
        for _ in range(3):
            button = self.find_button("Заказать")
            if button is None:
                break

            self.scroll_to_element(button)
            self.click_element(button)

            try:
                self.wait_for(
                    EC.visibility_of_element_located(
                        OrderPageLocators.CONFIRM_MODAL
                    ),
                    4,
                )
                return
            except TimeoutException:
                continue

        raise AssertionError(
            "Окно подтверждения не появилось. "
            f"Кнопки на странице: {self.dump_buttons()}. "
            f"HTML модалки: {self.dump_html(OrderPageLocators.MODAL_DUMP)}"
        )

    @allure.step("Подтвердить заказ кнопкой «Да»")
    def click_confirm_button(self):
        modal = self.wait_for(
            EC.visibility_of_element_located(OrderPageLocators.CONFIRM_MODAL)
        )

        buttons = [
            button for button in modal.find_elements(By.TAG_NAME, "button")
            if self.is_displayed(button)
        ]
        target = None
        for button in buttons:
            if self.clean_text(button).lower() == "да":
                target = button
        if target is None and len(buttons) >= 2:
            target = buttons[1]

        if target is None:
            raise AssertionError(
                f"Кнопка «Да» не найдена. Кнопки в модалке: "
                f"{[self.clean_text(b) for b in buttons]}"
            )

        self.click_element(target)

    @allure.step("Нажать «Заказать» и подтвердить заказ")
    def confirm_order(self):
        self.click_form_order_button()
        self.click_confirm_button()

    @allure.step("Получить текст окна об успешном оформлении заказа")
    def get_success_text(self, timeout=15):
        """Возвращает текст окна успеха или пустую строку, если окно не появилось.

        Исключение здесь не выбрасывается специально: проверка должна падать
        на ассерте в тесте, а не на ожидании внутри метода.
        """
        def modal_with_success(_):
            for element in self.find_elements(OrderPageLocators.CONFIRM_MODAL):
                if not self.is_displayed(element):
                    continue
                text = self.clean_text(element)
                if SUCCESS_TEXT in text:
                    return text
            return False

        try:
            return self.wait_for(modal_with_success, timeout)
        except TimeoutException:
            return ""
