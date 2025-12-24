import re
import time
from datetime import date, timedelta

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class HarelTravelPage(BasePage):
    MEUHEDT_URL = "https://www.meuhedet.co.il"
    NEXT_BTN = (By.CSS_SELECTOR, 'button[data-hrl-bo="wizard-next-button"]')

    def wait_for_new_window(self, old_handles, timeout=10):
        WebDriverWait(self.driver, timeout).until(lambda d: len(d.window_handles) > len(old_handles))
        new_handle = list(set(self.driver.window_handles) - set(old_handles))[0]
        self.driver.switch_to.window(new_handle)

    def click_wizard_next(self, timeout=12):
        end_time = time.time() + timeout
        last_exc = None

        while time.time() < end_time:
            try:
                btn = self.wait.until(EC.presence_of_element_located(self.NEXT_BTN))
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)

                def enabled():
                    b = self.driver.find_element(*self.NEXT_BTN)
                    disabled_attr = b.get_attribute("disabled")
                    aria_disabled = (b.get_attribute("aria-disabled") or "false").lower()
                    return (aria_disabled != "true") and (disabled_attr in (None, "", "false"))

                WebDriverWait(self.driver, 6).until(lambda d: enabled())

                try:
                    self.wait.until(EC.element_to_be_clickable(self.NEXT_BTN)).click()
                    return
                except Exception:
                    pass

                try:
                    btn = self.driver.find_element(*self.NEXT_BTN)
                    ActionChains(self.driver).move_to_element(btn).pause(0.15).click().perform()
                    return
                except Exception:
                    pass

                try:
                    btn = self.driver.find_element(*self.NEXT_BTN)
                    self.driver.execute_script("arguments[0].click();", btn)
                    return
                except Exception:
                    pass

                try:
                    btn = self.driver.find_element(*self.NEXT_BTN)
                    btn.send_keys(Keys.ENTER)
                    return
                except Exception:
                    pass

            except Exception as e:
                last_exc = e
                time.sleep(0.25)

        if last_exc:
            raise last_exc
        raise TimeoutError("Failed to click wizard next button in time")

    def set_react_masked_input(self, css_selector, value, settle=0.15):
        inp = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css_selector)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inp)
        ActionChains(self.driver).move_to_element(inp).pause(0.1).click().perform()

        inp.send_keys(Keys.CONTROL, "a")
        inp.send_keys(Keys.BACKSPACE)

        for ch in value:
            inp.send_keys(ch)
            time.sleep(0.03)

        self.driver.execute_script("""
            const el = arguments[0];
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
            el.blur();
        """, inp)

        time.sleep(settle)
        return inp

    def fill_exact(self, css, value):
        inp = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css)))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inp)
        ActionChains(self.driver).move_to_element(inp).pause(0.15).click().perform()
        inp.send_keys(Keys.CONTROL, "a")
        inp.send_keys(Keys.BACKSPACE)
        inp.send_keys(value)
        inp.send_keys(Keys.TAB)
        WebDriverWait(self.driver, 8).until(lambda d: (inp.get_attribute("value") or "") == value)

    def check_agreement_checkbox(self):
        cb_input_sel = (By.ID, "clientAgreement-checkbox")
        cb_wrap_sel = (By.CSS_SELECTOR, 'span[data-hrl-bo="policy-agreement-checkbox"]')
        cb_svg_sel = (By.CSS_SELECTOR, 'span[data-hrl-bo="policy-agreement-checkbox"] svg')

        def is_checked():
            return self.driver.find_element(*cb_input_sel).is_selected()

        cb_wrap = self.wait.until(EC.presence_of_element_located(cb_wrap_sel))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", cb_wrap)

        if not is_checked():
            try:
                ActionChains(self.driver).move_to_element(cb_wrap).pause(0.1).click().perform()
            except Exception:
                self.driver.execute_script("arguments[0].click();", cb_wrap)

        if not is_checked():
            try:
                svg = self.driver.find_element(*cb_svg_sel)
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", svg)
                ActionChains(self.driver).move_to_element(svg).pause(0.1).click().perform()
            except Exception:
                pass

        if not is_checked():
            try:
                cb_input = self.driver.find_element(*cb_input_sel)
                self.driver.execute_script("arguments[0].click();", cb_input)
            except Exception:
                pass

        if not is_checked():
            cb_input = self.driver.find_element(*cb_input_sel)
            self.driver.execute_script("""
                const el = arguments[0];
                el.checked = true;
                el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
            """, cb_input)

        WebDriverWait(self.driver, 10).until(lambda d: d.find_element(*cb_input_sel).is_selected())

    # ----------- FLOW -----------

    def open_meuhedet_and_click_purchase(self):
        self.driver.get(self.MEUHEDT_URL)

        purchase_btn = self.wait.until(EC.element_to_be_clickable((
            By.XPATH, "//span[contains(@class,'btn') and contains(@class,'btn-primary') and normalize-space()='לרכישה']"
        )))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", purchase_btn)
        self.driver.execute_script("arguments[0].click();", purchase_btn)

        handles_before = self.driver.window_handles[:]
        try:
            WebDriverWait(self.driver, 6).until(lambda d: "harel" in d.current_url.lower())
        except Exception:
            self.wait_for_new_window(handles_before, timeout=10)

        self.wait.until(lambda d: "harel" in d.current_url.lower())
        self.wait.until(EC.url_contains("/travel-policy"))

    def click_purchase_new_customer(self):
        before = self.driver.window_handles[:]
        first_purchase = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'button[data-hrl-bo="purchase-for-new-customer"]')
        ))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", first_purchase)
        self.driver.execute_script("arguments[0].click();", first_purchase)

        try:
            self.wait_for_new_window(before, timeout=8)
        except Exception:
            pass

    def select_destination_europe(self):
        self.wait.until(EC.url_contains("/travel-policy/wizard/destination"))
        europe = self.wait.until(EC.element_to_be_clickable((By.ID, "destination-3")))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", europe)
        ActionChains(self.driver).move_to_element(europe).pause(0.15).click().perform()
        self.click_wizard_next()

    def fill_dates_dynamic(self):
        self.wait.until(lambda d: "/wizard/date" in d.current_url.lower() or d.find_elements(By.ID, "travel_start_date"))

        tomorrow = date.today() + timedelta(days=1)
        end_day = tomorrow + timedelta(days=8)

        start_str = tomorrow.strftime("%d/%m/%Y")
        end_str = end_day.strftime("%d/%m/%Y")

        self.set_react_masked_input('input#travel_start_date', start_str)
        self.set_react_masked_input('input#travel_end_date', end_str)

        self.click_wizard_next()

    def fill_traveler_details(self):
        self.wait.until(EC.url_contains("/travel-policy/wizard/travelers"))

        female_box = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'div[data-hrl-bo="female_0"]')))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", female_box)
        self.driver.execute_script("arguments[0].click();", female_box)

        self.fill_exact('input[data-hrl-bo="firstNameHebrew_0_input"]', "דנה")
        self.fill_exact('input[data-hrl-bo="lastNameHebrew_0_input"]', "אבו")
        self.fill_exact('input[data-hrl-bo="firstNameEnglish_0_input"]', "DANA")
        self.fill_exact('input[data-hrl-bo="lastNameEnglish_0_input"]', "ABU")
        self.fill_exact('input[data-hrl-bo="idNumber_0_input"]', "123456782")

        # BirthDate (masked)
        birth = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[data-hrl-bo="birthDate_0_input"]')))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", birth)
        ActionChains(self.driver).move_to_element(birth).pause(0.15).click().perform()
        birth.send_keys(Keys.CONTROL, "a")
        birth.send_keys(Keys.BACKSPACE)
        for ch in "01011990":
            birth.send_keys(ch)
            time.sleep(0.04)
        birth.send_keys(Keys.TAB)

        WebDriverWait(self.driver, 10).until(lambda d: (
            len(re.sub(r"\D", "", birth.get_attribute("value") or "")) >= 8
            and (birth.get_attribute("aria-invalid") or "").lower() != "true"
        ))

        # Phone (masked)
        phone = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[data-hrl-bo="cellPhone_0_input"]')))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", phone)
        ActionChains(self.driver).move_to_element(phone).pause(0.15).click().perform()
        phone.send_keys(Keys.CONTROL, "a")
        phone.send_keys(Keys.BACKSPACE)
        for ch in "0501234567":
            phone.send_keys(ch)
            time.sleep(0.04)
        phone.send_keys(Keys.TAB)

        WebDriverWait(self.driver, 10).until(lambda d: (
            len(re.sub(r"\D", "", phone.get_attribute("value") or "")) == 10
            and (phone.get_attribute("aria-invalid") or "").lower() != "true"
        ))

        self.fill_exact('input[data-hrl-bo="email_0_input"]', "test@health.com")

        self.check_agreement_checkbox()
        self.click_wizard_next()

    # ✅ זה השם שהטסט קורא לו
    def assert_coverages_and_coverage_36(self):
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-hrl-bo="category-2"]')))

        el_36 = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-hrl-bo="notHiddenCover-36"]')))
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el_36)

        name_36 = self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'h3[data-hrl-bo="coverage-name-36"]'))
        ).text.strip()

        try:
            price_36 = self.wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, 'span[data-hrl-bo="coverage-price-36"]'))
            ).text.strip()
        except Exception:
            candidates = el_36.find_elements(By.XPATH, ".//*[contains(normalize-space(.), '$')]")
            price_36 = (candidates[0].text.strip() if candidates else "").strip()

        assert el_36.get_attribute("aria-pressed") == "true", "❌ Coverage 36 should be selected"
        assert "חבות כלפי צד ג" in name_36, f"❌ Unexpected name for 36: {name_36}"
        assert price_36 == "$0.00", f"❌ Unexpected price for 36: {price_36}"
