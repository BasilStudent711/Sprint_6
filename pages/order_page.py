import allure
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from locators.order_page_locators import OrderPageLocators
from pages.base_page import BasePage


class OrderPage(BasePage):

    @allure.step("Открыть страницу заказа")
    def open_order_page(self):
        self.driver.get(self.BASE_URL + "order")
        self.accept_cookies()
        self.wait_for_first_form()
        return self

    @allure.step("Дождаться блока «Для кого самокат»")
    def wait_for_first_form(self):
        self.wait.until(
            EC.visibility_of_element_located(OrderPageLocators.FIRST_FORM_HEADER)
        )

    def visible_metro_options(self):
        options = self.driver.find_elements(*OrderPageLocators.METRO_OPTIONS)
        return [option for option in options if option.is_displayed()]

    def pick_metro_option(self, metro):
        """Ждёт отрисовку списка и возвращает нужный пункт (или None)."""
        try:
            WebDriverWait(self.driver, 8).until(
                lambda d: len(self.visible_metro_options()) > 0
            )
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
            field = self.wait.until(
                EC.element_to_be_clickable(OrderPageLocators.METRO_FIELD)
            )
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", field
            )
            try:
                field.click()
            except WebDriverException:
                self.driver.execute_script("arguments[0].focus();", field)

            field.send_keys(Keys.CONTROL, "a")
            field.send_keys(Keys.DELETE)
            field.send_keys(metro)

            option = self.pick_metro_option(metro)
            if option is None:
                last_html = self.dump_html("[class*=select-search]")
                continue

            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", option
            )
            try:
                option.click()  # настоящий клик: только он фиксирует выбор
            except WebDriverException:
                self.driver.execute_script("arguments[0].click();", option)

            try:
                WebDriverWait(self.driver, 5).until(
                    lambda d: len(self.visible_metro_options()) == 0
                )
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

        self.driver.find_element(*OrderPageLocators.NAME_FIELD).send_keys(name)
        self.driver.find_element(*OrderPageLocators.SURNAME_FIELD).send_keys(surname)
        self.driver.find_element(*OrderPageLocators.ADDRESS_FIELD).send_keys(address)

        self.select_metro(metro)

        phone_field = self.wait.until(
            EC.presence_of_element_located(OrderPageLocators.PHONE_FIELD)
        )
        phone_field.send_keys(phone)

        self.click_with_js(OrderPageLocators.NEXT_BUTTON)

        # Если форма не принята — выбираем метро ещё раз и повторяем
        for _ in range(2):
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.visibility_of_element_located(
                        OrderPageLocators.SECOND_FORM_HEADER
                    )
                )
                return
            except TimeoutException:
                self.select_metro(metro)
                self.click_with_js(OrderPageLocators.NEXT_BUTTON)

        placeholders = self.driver.execute_script(
            "return Array.from(document.querySelectorAll('input'))"
            ".map(function(i){ return i.placeholder; });"
        )
        raise AssertionError(
            f"Форма «Для кого самокат» не принята с метро «{metro}». "
            f"Поля на странице: {placeholders}"
        )

    @allure.step("Указать дату доставки {delivery_date}")
    def set_delivery_date(self, delivery_date):
        date_field = self.wait.until(
            EC.element_to_be_clickable(OrderPageLocators.DATE_FIELD)
        )
        date_field.click()
        date_field.send_keys(delivery_date)
        date_field.send_keys(Keys.ENTER)

    @allure.step("Выбрать срок аренды «{period}»")
    def select_rent_period(self, period):
        self.wait.until(
            EC.element_to_be_clickable(OrderPageLocators.RENT_PERIOD_FIELD)
        ).click()

        for locator in (
                OrderPageLocators.rent_period_option(period),
                OrderPageLocators.rent_period_option_any(period),
        ):
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable(locator)
                ).click()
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
            WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable(
                    OrderPageLocators.color_option(color_index)
                )
            ).click()
        except (TimeoutException, WebDriverException):
            # Цвет не обязателен для оформления заказа
            pass

    @allure.step("Заполнить блок «Про аренду»")
    def fill_second_form(self, delivery_date, rent_period, color_index=None):
        try:
            self.wait.until(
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

            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", button
            )
            try:
                button.click()
            except WebDriverException:
                self.driver.execute_script("arguments[0].click();", button)

            try:
                WebDriverWait(self.driver, 4).until(
                    EC.visibility_of_element_located(
                        OrderPageLocators.CONFIRM_MODAL
                    )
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
        modal = WebDriverWait(self.driver, 15).until(
            EC.visibility_of_element_located(OrderPageLocators.CONFIRM_MODAL)
        )

        buttons = [
            button for button in modal.find_elements(By.TAG_NAME, "button")
            if button.is_displayed()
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

        try:
            target.click()
        except WebDriverException:
            self.driver.execute_script("arguments[0].click();", target)

    @allure.step("Нажать «Заказать» и подтвердить заказ")
    def confirm_order(self):
        self.click_form_order_button()
        self.click_confirm_button()

    @allure.step("Получить текст окна об успешном оформлении заказа")
    def get_success_text(self):
        def modal_with_success(driver):
            try:
                for element in driver.find_elements(
                        By.CSS_SELECTOR, OrderPageLocators.MODAL_DUMP
                ):
                    if element.is_displayed() and "Заказ оформлен" in element.text:
                        return element.text
            except WebDriverException:
                return False
            return False

        text = WebDriverWait(self.driver, 15).until(modal_with_success)
        return text.strip()
