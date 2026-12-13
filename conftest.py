import pytest
from selenium import webdriver

from pages.base_page import BasePage


@pytest.fixture
def driver():
    options = webdriver.FirefoxOptions()
    driver = webdriver.Firefox(options=options)
    driver.set_window_size(1366, 768)
    driver.get(BasePage.BASE_URL)

    yield driver
    driver.quit()
