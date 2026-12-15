import allure
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from locators.base_page_locators import BasePageLocators

DEFAULT_TIMEOUT = 15


class BasePage:

    def __init__(self, driver):
        self.driver = driver

    # ---------------------------------------------------------------- ожидания

    @allure.step("Дождаться выполнения условия")
    def wait_for(self, condition, timeout=DEFAULT_TIMEOUT):
        return WebDriverWait(self.driver, timeout).until(condition)

    @allure.step("Дождаться, что URL содержит «{part}»")
    def wait_for_url_contains(self, part, timeout=20):
        self.wait_for(EC.url_contains(part), timeout)
        return self.get_current_url()

    @allure.step("Дождаться URL {url}")
    def wait_for_url_to_be(self, url, timeout=DEFAULT_TIMEOUT):
        self.wait_for(EC.url_to_be(url), timeout)
        return self.get_current_url()

    # --------------------------------------------------------------- навигация

    @allure.step("Открыть страницу {url}")
    def open_url(self, url):
        self.driver.get(url)

    def get_current_url(self):
        return self.driver.current_url

    @allure.step("Переключиться на новое окно")
    def switch_to_new_window(self):
        self.wait_for(EC.number_of_windows_to_be(2), 20)
        self.driver.switch_to.window(self.driver.window_handles[-1])

    # ---------------------------------------------------------- поиск элементов

    def find_element(self, locator):
        return self.driver.find_element(*locator)

    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    @allure.step("Найти видимые элементы {locator}")
    def find_visible_elements(self, locator):
        elements = self.find_elements(locator)
        return [element for element in elements if element.is_displayed()]

    # --------------------------------------------------------- свойства элемента

    def is_displayed(self, element):
        return element.is_displayed()

    def is_enabled(self, element):
        return element.is_enabled()

    def get_attribute(self, element, name):
        return element.get_attribute(name)

    def clean_text(self, element):
        try:
            return element.text.replace("\xa0", " ").strip()
        except WebDriverException:
            return ""

    # ---------------------------------------------------------------- действия

    @allure.step("Клик по элементу")
    def click_element(self, element):
        try:
            element.click()
        except WebDriverException:
            self.js_click(element)

    @allure.step("Клик по элементу через JavaScript")
    def js_click(self, element):
        self.driver.execute_script("arguments[0].click();", element)

    @allure.step("Клик по элементу {locator} через JavaScript")
    def click_with_js(self, locator):
        element = self.wait_for(EC.presence_of_element_located(locator))
        self.scroll_to_element(element)
        self.js_click(element)

    @allure.step("Прокрутить страницу к элементу")
    def scroll_to_element(self, element):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )

    @allure.step("Перевести фокус на элемент")
    def focus_element(self, element):
        self.driver.execute_script("arguments[0].focus();", element)

    def send_keys(self, element, *values):
        element.send_keys(*values)

    def execute_script(self, script, *args):
        return self.driver.execute_script(script, *args)

    # ------------------------------------------------- общие элементы всех страниц

    @allure.step("Принять куки")
    def accept_cookies(self):
        try:
            cookie_button = self.wait_for(
                EC.element_to_be_clickable(BasePageLocators.COOKIE_BUTTON), 5
            )
            self.click_element(cookie_button)
        except TimeoutException:
            pass

    @allure.step("Клик по кнопке «Заказать»")
    def click_order_button(self, locator=BasePageLocators.HEADER_ORDER_BUTTON):
        self.accept_cookies()
        self.click_with_js(locator)

    @allure.step("Клик по логотипу «Самокат»")
    def click_logo_scooter(self):
        logo = self.wait_for(
            EC.element_to_be_clickable(BasePageLocators.LOGO_SCOOTER)
        )
        self.click_element(logo)

    @allure.step("Клик по логотипу «Яндекс»")
    def click_logo_yandex(self):
        self.accept_cookies()
        logo = self.wait_for(
            EC.element_to_be_clickable(BasePageLocators.LOGO_YANDEX)
        )
        self.click_element(logo)

    # --------------------------------------------------------------- диагностика

    @allure.step("Найти видимую кнопку с текстом «{text}»")
    def find_button(self, text, exact=False):
        """Возвращает последнюю ВИДИМУЮ кнопку с нужным текстом.

        Скрытые копии формы в DOM игнорируются — именно из-за них
        XPath-локаторы уходят в таймаут.
        """
        found = None
        for button in self.find_elements((By.TAG_NAME, "button")):
            if not self.is_displayed(button):
                continue
            label = self.clean_text(button)
            if (label == text) if exact else (text in label):
                found = button
        return found

    def dump_buttons(self):
        """Список всех кнопок страницы для диагностики при падении."""
        result = []
        for button in self.find_elements((By.TAG_NAME, "button")):
            result.append(
                f"text={self.clean_text(button)!r} "
                f"displayed={self.is_displayed(button)} "
                f"enabled={self.is_enabled(button)} "
                f"class={self.get_attribute(button, 'class')}"
            )
        return result

    @allure.step("Получить HTML элемента {css_selector}")
    def dump_html(self, css_selector, limit=2500):
        return self.execute_script(
            "var el = document.querySelector(arguments[0]);"
            "return el ? el.outerHTML.substring(0, arguments[1])"
            " : 'НЕ НАЙДЕНО: ' + arguments[0];",
            css_selector,
            limit,
        )
