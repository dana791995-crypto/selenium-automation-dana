import time

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    def __init__(self, driver, timeout=25):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url: str):
        self.driver.get(url)

    def wait_visible(self, by, value):
        return self.wait.until(EC.visibility_of_element_located((by, value)))

    def click(self, by, value, msg=None):
        el = self.wait.until(EC.element_to_be_clickable((by, value)))
        el.click()
        if msg:
            print(msg)
        return el

    def click_retry(self, by, value, msg=None, retries=5, sleep=0.3):
        """
        Click with retry for dynamic pages (handles StaleElementReferenceException).
        """
        last_exc = None
        for _ in range(retries):
            try:
                el = self.wait.until(EC.element_to_be_clickable((by, value)))
                el.click()
                if msg:
                    print(msg)
                return el
            except StaleElementReferenceException as e:
                last_exc = e
                time.sleep(sleep)
        raise last_exc

    def type_text(self, by, value, text, msg=None, clear=True):
        el = self.wait.until(EC.element_to_be_clickable((by, value)))
        if clear:
            el.clear()
        el.send_keys(text)
        if msg:
            print(msg)
        return el
