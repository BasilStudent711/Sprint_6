from selenium.webdriver.common.by import By


class BasePageLocators:
    LOGO_SCOOTER = (By.CSS_SELECTOR, "a[class*='Header_LogoScooter']")
    LOGO_YANDEX = (By.CSS_SELECTOR, "a[class*='Header_LogoYandex']")
    HEADER_ORDER_BUTTON = (By.XPATH, "(//button[normalize-space()='Заказать'])[1]")
    BOTTOM_ORDER_BUTTON = (By.XPATH, "(//button[normalize-space()='Заказать'])[2]")
    COOKIE_BUTTON = (By.ID, "rcc-confirm-button")
