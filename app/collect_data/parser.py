import asyncio
import re
import os
from playwright.async_api import async_playwright, Page, TimeoutError as PlaywrightTimeoutError


async def have_homework(student_page: Page) -> bool:
    """Checks if there are active lesson cards on the page."""
    try:
        await student_page.locator(".student-lessons-view__lesson-name-text").first.wait_for(timeout=5000)
        return True
    except PlaywrightTimeoutError:
        return False


async def collect_lesson_screenshots(student_page: Page, telegram_id: int) -> list[str]:
    """Iterates through all task tabs (1, 2, 3...) and saves screenshots to the media/ folder."""
    os.makedirs("media", exist_ok=True)
    saved_paths: list[str] = []

    task_num = 1
    while True:
        # Find the button with the task number (exact text match: "1", "2", "3"...)
        tab_btn = student_page.get_by_role("button", name=str(task_num), exact=True)

        # If there is no button with the next number, then there are no more tasks in the lesson
        if not await tab_btn.is_visible():
            break

        continue_btn = student_page.get_by_role("button", name=re.compile(r"Продолжение", re.I)).first
        if await continue_btn.is_visible():
            await continue_btn.click()
            await asyncio.sleep(1)

        await tab_btn.click()
        await asyncio.sleep(1.5)  # Wait for the conditions and images inside the card to load

        file_path = f"media/user_{telegram_id}_task_{task_num}.png"
        await student_page.screenshot(path=file_path, full_page=True)
        saved_paths.append(file_path)

        task_num += 1

    return saved_paths


async def open_first_task(login: str, school_code: str, telegram_id: int = 0) -> list[str] | None:
    """Logs in to Yandex Uchebnik, opens the first lesson, and collects screenshots of all tasks."""
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        await page.goto("https://education.yandex.ru/uchebnik/main")
        await page.get_by_role("button", name="Открыть Яндекс Учебник").click()

        # Catch the opening of a new tab after clicking "Student"
        async with page.expect_popup() as popup_info:
            await page.get_by_role("link", name="Ученик").click()
        student_page = await popup_info.value
        await student_page.wait_for_load_state("domcontentloaded")

        # Character-by-character input of login and school code
        login_input = student_page.get_by_role("textbox", name="Логин")
        await login_input.click()
        await login_input.press_sequentially(login, delay=100)

        code_input = student_page.get_by_role("textbox", name="Код школы")
        await code_input.click()
        await code_input.press_sequentially(school_code, delay=100)

        await student_page.get_by_role("button", name="Войти").click()
        await student_page.get_by_role("link", name="Информатика").click()

        if await have_homework(student_page):
            await student_page.locator(".student-lessons-view__lesson").first.click()
            await asyncio.sleep(2.5)

            try:
                cookie_btn = student_page.get_by_role("button", name=re.compile(r"Allow all|Принять", re.I)).first
                await cookie_btn.click(timeout=3000)
            except PlaywrightTimeoutError:
                pass

            # Collect screenshots of all tasks and return a list of paths for the DB and neural network
            screenshots = await collect_lesson_screenshots(student_page, telegram_id)
            return screenshots

        return None
