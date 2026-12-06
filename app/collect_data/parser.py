import asyncio
from playwright.async_api import async_playwright
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

async def have_homework(student_page) -> bool:
    try:
        await student_page.locator(".student-lessons-view__lesson-name-text").first.wait_for(timeout=5000)
    except PlaywrightTimeoutError:
        return False
    return True

async def open_first_task(login: str, school_code: str) -> str | None:
    """Авторизуется в Яндекс Учебнике и открывает первое доступное задание."""
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto("https://education.yandex.ru/uchebnik/main")
        await page.get_by_role("button", name="Открыть Яндекс Учебник").click()

        # We catch the opening of a new tab after clicking on "Student"
        async with page.expect_popup() as popup_info:
            await page.get_by_role("link", name="Ученик").click()
        student_page = await popup_info.value
        await student_page.wait_for_load_state("domcontentloaded")

        # Enter your login one letter at a time with a 100 ms delay
        login_input = student_page.get_by_role("textbox", name="Логин")
        await login_input.click()
        await login_input.press_sequentially(login, delay=100)

        # Enter the school code one letter at a time
        code_input = student_page.get_by_role("textbox", name="Код школы")
        await code_input.click()
        await code_input.press_sequentially(school_code, delay=100)

        await student_page.get_by_role("button", name="Войти").click()
        await student_page.get_by_role("link", name="Информатика").click()

        # Checking the homework
        if await have_homework(student_page):
            await student_page.locator(".student-lessons-view__lesson").first.click()
            await asyncio.sleep(2.5)

            # # Здесь вынести в отдельную функцию и через цикл
            await student_page.get_by_role("button", name="1").click()
            await asyncio.sleep(1.5)
            await student_page.get_by_role("button", name="2").click()
            await asyncio.sleep(1.5)
            await student_page.get_by_role("button", name="3").click()
            await asyncio.sleep(1.5)
            await student_page.get_by_role("button", name="4").click()
            await asyncio.sleep(1.5)
            await student_page.get_by_role("button", name="5").click()
            await asyncio.sleep(1.5)
            await student_page.get_by_role("button", name="6").click()

            return "OK"
        else:
            await student_page.screenshot(path="full_page.png", full_page=True)
            return None

        await context.close()
        await browser.close()
