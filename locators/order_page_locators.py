from selenium.webdriver.common.by import By


class OrderPageLocators:
    FIRST_FORM_HEADER = (By.XPATH, "//div[normalize-space()='Для кого самокат']")
    SECOND_FORM_HEADER = (By.XPATH, "//div[normalize-space()='Про аренду']")

    NAME_FIELD = (By.XPATH, "//input[@placeholder='* Имя']")
    SURNAME_FIELD = (By.XPATH, "//input[@placeholder='* Фамилия']")
    ADDRESS_FIELD = (By.XPATH, "//input[@placeholder='* Адрес: куда привезти заказ']")
    METRO_FIELD = (By.XPATH, "//input[contains(@class,'select-search__input')]")
    PHONE_FIELD = (By.XPATH, "//input[@placeholder='* Телефон: на него позвонит курьер']")
    NEXT_BUTTON = (By.XPATH, "//button[normalize-space()='Далее']")

    METRO_OPTIONS = (
        By.CSS_SELECTOR,
        "[class*='select-search__option']:not([class*='select-search__options'])",
    )

    DATE_FIELD = (By.XPATH, "//input[@placeholder='* Когда привезти самокат']")
    RENT_PERIOD_FIELD = (By.XPATH, "//div[contains(@class,'Dropdown-control')]")

    CONFIRM_MODAL = (By.CSS_SELECTOR, "[class*=Order_Modal]")
    MODAL_DUMP = "[class*=Order_Modal]"

    @staticmethod
    def rent_period_option(period):
        return (
            By.XPATH,
            f"//div[contains(@class,'Dropdown-option') "
            f"and contains(normalize-space(),'{period}')]",
        )

    @staticmethod
    def rent_period_option_any(period):
        return (
            By.XPATH,
            f"//*[contains(@class,'Dropdown-menu')]"
            f"//*[normalize-space(text())='{period}']",
        )

    @staticmethod
    def color_option(index):
        """index: 1 — «чёрный жемчуг», 2 — «серая безысходность»."""
        return (
            By.XPATH,
            f"(//div[contains(@class,'Order_Checkboxes')]//label)[{index}]",
        )
