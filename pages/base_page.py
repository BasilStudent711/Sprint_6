import allure
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from locators.base_page_locators import BasePageLocators


class BasePage:
    BASE_URL = "https://qa-scooter.praktikum-services.ru/"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    @allure.step("Принять куки")
    def accept_cookies(self):
        try:
            WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable(BasePageLocators.COOKIE_BUTTON)
            ).click()
        except TimeoutException:
            pass

    def clean_text(self, element):
        try:
            return element.text.replace("\xa0", " ").strip()
        except WebDriverException:
            return ""

    @allure.step("Найти видимую кнопку с текстом «{text}»")
    def find_button(self, text, exact=False):
        """Возвращает последнюю ВИДИМУЮ кнопку с нужным текстом.

        Скрытые копии формы в DOM игнорируются — именно из-за них
        XPath-локаторы уходят в таймаут.
        """
        found = None
        for button in self.driver.find_elements(By.TAG_NAME, "button"):
            if not button.is_displayed():
                continue
            label = self.clean_text(button)
            if (label == text) if exact else (text in label):
                found = button
        return found

    def dump_buttons(self):
        """Список всех кнопок страницы для диагностики при падении."""
        result = []
        for button in self.driver.find_elements(By.TAG_NAME, "button"):
            result.append(
                f"text={self.clean_text(button)!r} "
                f"displayed={button.is_displayed()} "
                f"enabled={button.is_enabled()} "
                f"class={button.get_attribute('class')}"
            )
        return result

    @allure.step("Получить HTML элемента {css_selector}")
    def dump_html(self, css_selector, limit=2500):
        return self.driver.execute_script(
            "var el = document.querySelector(arguments[0]);"
            "return el ? el.outerHTML.substring(0, arguments[1])"
            " : 'НЕ НАЙДЕНО: ' + arguments[0];",
            css_selector,
            limit,
        )

    @allure.step("Клик по элементу {locator} через JavaScript")
    def click_with_js(self, locator):
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )
        self.driver.execute_script("arguments[0].click();", element)

    @allure.step("Клик по кнопке «Заказать»")
    def click_order_button(self, locator=BasePageLocators.HEADER_ORDER_BUTTON):
        self.accept_cookies()
        self.click_with_js(locator)

    @allure.step("Клик по логотипу «Самокат»")
    def click_logo_scooter(self):
        self.wait.until(
            EC.element_to_be_clickable(BasePageLocators.LOGO_SCOOTER)
        ).click()

    @allure.step("Клик по логотипу «Яндекс»")
    def click_logo_yandex(self):
        self.accept_cookies()
        self.wait.until(
            EC.element_to_be_clickable(BasePageLocators.LOGO_YANDEX)
        ).click()

    def get_current_url(self):
        return self.driver.current_url

    @allure.step("Переключиться на новое окно")
    def switch_to_new_window(self):
        WebDriverWait(self.driver, 20).until(EC.number_of_windows_to_be(2))
        self.driver.switch_to.window(self.driver.window_handles[-1])

    @allure.step("Дождаться, что URL содержит «{part}»")
    def wait_for_url_contains(self, part, timeout=20):
        WebDriverWait(self.driver, timeout).until(EC.url_contains(part))
        return self.driver.current_url

    @allure.step("Дождаться URL {url}")
    def wait_for_url_to_be(self, url, timeout=15):
        WebDriverWait(self.driver, timeout).until(EC.url_to_be(url))
        return self.driver.current_url
