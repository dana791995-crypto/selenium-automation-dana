from datetime import date, timedelta
import re
import time

import allure  # ✅ כדי שזה יופיע יפה ב-Allure

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def wait_for_new_window(driver, old_handles, timeout=10):
    WebDriverWait(driver, timeout).until(lambda d: len(d.window_handles) > len(old_handles))
    new_handle = list(set(driver.window_handles) - set(old_handles))[0]
    driver.switch_to.window(new_handle)


def click_wizard_next(driver, wait, timeout=12):
    selector = (By.CSS_SELECTOR, 'button[data-hrl-bo="wizard-next-button"]')
    end_time = time.time() + timeout
    last_exc = None

    while time.time() < end_time:
        try:
            btn = wait.until(EC.presence_of_element_located(selector))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)

            def enabled():
                b = driver.find_element(*selector)
                disabled_attr = b.get_attribute("disabled")
                aria_disabled = (b.get_attribute("aria-disabled") or "false").lower()
                return (aria_disabled != "true") and (disabled_attr in (None, "", "false"))

            WebDriverWait(driver, 6).until(lambda d: enabled())

            # 1) normal click
            try:
                wait.until(EC.element_to_be_clickable(selector)).click()
                return
            except Exception:
                pass

            # 2) Actions click
            try:
                btn = driver.find_element(*selector)
                ActionChains(driver).move_to_element(btn).pause(0.15).click().perform()
                return
            except Exception:
                pass

            # 3) JS click
            try:
                btn = driver.find_element(*selector)
                driver.execute_script("arguments[0].click();", btn)
                return
            except Exception:
                pass

            # 4) ENTER
            try:
                btn = driver.find_element(*selector)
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


def set_react_masked_input(driver, wait, css_selector, value, settle=0.15):
    inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css_selector)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inp)
    ActionChains(driver).move_to_element(inp).pause(0.1).click().perform()

    inp.send_keys(Keys.CONTROL, "a")
    inp.send_keys(Keys.BACKSPACE)

    for ch in value:
        inp.send_keys(ch)
        time.sleep(0.03)

    driver.execute_script("""
        const el = arguments[0];
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
        el.blur();
    """, inp)

    time.sleep(settle)
    return inp


def fill_exact(driver, wait, css, value):
    inp = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, css)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inp)
    ActionChains(driver).move_to_element(inp).pause(0.15).click().perform()
    inp.send_keys(Keys.CONTROL, "a")
    inp.send_keys(Keys.BACKSPACE)
    inp.send_keys(value)
    inp.send_keys(Keys.TAB)
    WebDriverWait(driver, 8).until(lambda d: (inp.get_attribute("value") or "") == value)


def check_agreement_checkbox(driver, wait):
    """
    Robust check for Material-UI checkbox:
    Prefer clicking wrapper (data-hrl-bo="policy-agreement-checkbox"),
    fallback to svg, then force checked with events.
    """
    cb_input_sel = (By.ID, "clientAgreement-checkbox")
    cb_wrap_sel = (By.CSS_SELECTOR, 'span[data-hrl-bo="policy-agreement-checkbox"]')
    cb_svg_sel = (By.CSS_SELECTOR, 'span[data-hrl-bo="policy-agreement-checkbox"] svg')

    def is_checked():
        return driver.find_element(*cb_input_sel).is_selected()

    cb_input = wait.until(EC.presence_of_element_located(cb_input_sel))
    cb_wrap = wait.until(EC.presence_of_element_located(cb_wrap_sel))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", cb_wrap)

    # Try 1: click wrapper (best for MUI)
    if not is_checked():
        try:
            ActionChains(driver).move_to_element(cb_wrap).pause(0.1).click().perform()
        except Exception:
            driver.execute_script("arguments[0].click();", cb_wrap)

    # Try 2: click svg
    if not is_checked():
        try:
            svg = driver.find_element(*cb_svg_sel)
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", svg)
            ActionChains(driver).move_to_element(svg).pause(0.1).click().perform()
        except Exception:
            pass

    # Try 3: click input via JS
    if not is_checked():
        try:
            cb_input = driver.find_element(*cb_input_sel)
            driver.execute_script("arguments[0].click();", cb_input)
        except Exception:
            pass

    # Try 4: force checked + dispatch events
    if not is_checked():
        cb_input = driver.find_element(*cb_input_sel)
        driver.execute_script("""
            const el = arguments[0];
            el.checked = true;
            el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
        """, cb_input)

    WebDriverWait(driver, 10).until(lambda d: d.find_element(*cb_input_sel).is_selected())
    print("✅ Agreement checkbox checked")


# ✅ זה מה שחסר לך כדי ש-pytest יאסוף את הקובץ כטסט
@allure.title("Travel Insurance - Redirect to Harel + Wizard Flow")
def test_travel_insurance_redirect_to_harel():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    wait = WebDriverWait(driver, 30)

    try:
        # ========= Meuhedet =========
        driver.get("https://www.meuhedet.co.il")

        purchase_btn = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//span[contains(@class,'btn') and contains(@class,'btn-primary') and normalize-space()='לרכישה']"
        )))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", purchase_btn)
        driver.execute_script("arguments[0].click();", purchase_btn)

        # switch to Harel (same window OR new window)
        handles_before = driver.window_handles[:]
        try:
            WebDriverWait(driver, 6).until(lambda d: "harel" in d.current_url.lower())
        except Exception:
            wait_for_new_window(driver, handles_before, timeout=10)

        wait.until(lambda d: "harel" in d.current_url.lower())
        wait.until(EC.url_contains("/travel-policy"))

        # ========= Harel landing purchase =========
        before = driver.window_handles[:]
        first_purchase = wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'button[data-hrl-bo="purchase-for-new-customer"]')
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", first_purchase)
        driver.execute_script("arguments[0].click();", first_purchase)

        # sometimes opens new window
        try:
            wait_for_new_window(driver, before, timeout=8)
        except Exception:
            pass

        # ========= Destination =========
        wait.until(EC.url_contains("/travel-policy/wizard/destination"))
        print("✅ Arrived at Destination Wizard:", driver.current_url)

        europe = wait.until(EC.element_to_be_clickable((By.ID, "destination-3")))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", europe)
        ActionChains(driver).move_to_element(europe).pause(0.15).click().perform()

        click_wizard_next(driver, wait, timeout=12)

        # ========= Dates =========
        wait.until(lambda d: "/wizard/date" in d.current_url.lower() or d.find_elements(By.ID, "travel_start_date"))
        print("✅ Arrived at Dates:", driver.current_url)

        tomorrow = date.today() + timedelta(days=1)
        end_day = tomorrow + timedelta(days=8)
        start_str = tomorrow.strftime("%d/%m/%Y")
        end_str = end_day.strftime("%d/%m/%Y")

        start_input = set_react_masked_input(driver, wait, 'input#travel_start_date', start_str)
        end_input = set_react_masked_input(driver, wait, 'input#travel_end_date', end_str)

        print("✅ Dynamic dates:", start_str, "->", end_str)
        print("🗓️ start value:", start_input.get_attribute("value"))
        print("🗓️ end   value:", end_input.get_attribute("value"))

        click_wizard_next(driver, wait, timeout=12)

        # ========= Travelers =========
        wait.until(EC.url_contains("/travel-policy/wizard/travelers"))
        print("✅ Arrived at Travelers. Current URL:", driver.current_url)

        # Gender (female)
        female_box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'div[data-hrl-bo="female_0"]')))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", female_box)
        driver.execute_script("arguments[0].click();", female_box)

        fill_exact(driver, wait, 'input[data-hrl-bo="firstNameHebrew_0_input"]', "דנה")
        fill_exact(driver, wait, 'input[data-hrl-bo="lastNameHebrew_0_input"]', "אבו")
        fill_exact(driver, wait, 'input[data-hrl-bo="firstNameEnglish_0_input"]', "DANA")
        fill_exact(driver, wait, 'input[data-hrl-bo="lastNameEnglish_0_input"]', "ABU")
        fill_exact(driver, wait, 'input[data-hrl-bo="idNumber_0_input"]', "123456782")

        # BirthDate (masked)
        birth = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[data-hrl-bo="birthDate_0_input"]')))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", birth)
        ActionChains(driver).move_to_element(birth).pause(0.15).click().perform()
        birth.send_keys(Keys.CONTROL, "a")
        birth.send_keys(Keys.BACKSPACE)
        for ch in "01011990":
            birth.send_keys(ch)
            time.sleep(0.04)
        birth.send_keys(Keys.TAB)

        WebDriverWait(driver, 10).until(lambda d: (
            len(re.sub(r"\D", "", birth.get_attribute("value") or "")) >= 8
            and (birth.get_attribute("aria-invalid") or "").lower() != "true"
        ))
        print("🎂 BirthDate set to:", birth.get_attribute("value"))

        # Phone (masked)
        phone = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[data-hrl-bo="cellPhone_0_input"]')))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", phone)
        ActionChains(driver).move_to_element(phone).pause(0.15).click().perform()
        phone.send_keys(Keys.CONTROL, "a")
        phone.send_keys(Keys.BACKSPACE)
        for ch in "0501234567":
            phone.send_keys(ch)
            time.sleep(0.04)
        phone.send_keys(Keys.TAB)

        WebDriverWait(driver, 10).until(lambda d: (
            len(re.sub(r"\D", "", phone.get_attribute("value") or "")) == 10
            and (phone.get_attribute("aria-invalid") or "").lower() != "true"
        ))
        print("📱 Phone set to:", phone.get_attribute("value"))

        fill_exact(driver, wait, 'input[data-hrl-bo="email_0_input"]', "test@health.com")

        # ========= Agreement checkbox (FIXED) =========
        check_agreement_checkbox(driver, wait)

        # ========= Click NEXT to coverages =========
        click_wizard_next(driver, wait, timeout=12)
        print("✅ Clicked NEXT to coverages")

        # ===== Verify coverages page loaded =====
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-hrl-bo="category-2"]')))
        print("✅ Coverages page loaded (category-2)")

        # ===== Verify specific coverages =====
        # 36 צד ג' - selected, price $0.00
        el_36 = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-hrl-bo="notHiddenCover-36"]')))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el_36)

        name_36 = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'h3[data-hrl-bo="coverage-name-36"]'))).text.strip()

        # try exact price selector, else fallback inside the card
        try:
            price_36 = wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, 'span[data-hrl-bo="coverage-price-36"]'))
            ).text.strip()
        except Exception:
            candidates = el_36.find_elements(By.XPATH, ".//*[contains(normalize-space(.), '$')]")
            price_36 = (candidates[0].text.strip() if candidates else "").strip()

        assert el_36.get_attribute("aria-pressed") == "true", "❌ Coverage 36 should be selected"
        assert "חבות כלפי צד ג" in name_36, f"❌ Unexpected name for 36: {name_36}"
        assert price_36 == "$0.00", f"❌ Unexpected price for 36: {price_36}"
        print("✅ 36 OK:", name_36, price_36, "selected=", el_36.get_attribute("aria-pressed"))

    finally:
        driver.quit()
