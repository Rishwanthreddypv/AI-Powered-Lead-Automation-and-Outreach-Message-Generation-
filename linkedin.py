import re
import pandas as pd
from datetime import datetime
from playwright.sync_api import sync_playwright
CSV_FILE = "outreach_messages.csv"
TEST_MODE = True
TEST_ROWS = 1
def save_csv(df):
    df.to_csv(CSV_FILE, index=False)

def open_message_composer(page, profile_url):

    page.goto(
        profile_url,
        wait_until="domcontentloaded"
    )

    page.wait_for_timeout(3000)

    message_link = (
        page.locator("a")
        .filter(has_text="Message")
        .first
    )

    href = message_link.get_attribute("href")

    if not href:
        raise Exception("Message link not found")

    page.goto(
        "https://www.linkedin.com" + href,
        wait_until="domcontentloaded"
    )

    page.wait_for_timeout(3000)


def send_message(page, message):

    message_area = (
        page.get_by_role("paragraph")
        .filter(has_text=re.compile(r"^$"))
        .first
    )

    message_area.click()

    page.wait_for_timeout(500)

    page.keyboard.insert_text(message)

    page.wait_for_timeout(1500)

    send_button = page.get_by_role(
        "button",
        name="Send",
        exact=True
    )

    send_button.click()

    page.wait_for_timeout(3000)
df = pd.read_csv(
    CSV_FILE,
    dtype=str
).fillna("")

if TEST_MODE:
    rows_to_process = df.head(TEST_ROWS)
else:
    rows_to_process = df
with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        slow_mo=300
    )

    context = browser.new_context(
        storage_state="linkedin_session.json"
    )

    page = context.new_page()

    for index, row in rows_to_process.iterrows():

        if (
            str(
                row.get(
                    "linkedin_status",
                    ""
                )
            )
            .strip()
            .lower()
            == "sent"
        ):
            print(
                f"Skipping row {index}"
            )
            continue

        linkedin_url = str(
            row["linkedin_url"]
        ).strip()

        linkedin_message = str(
            row["linkedin_message"]
        ).strip()

        if not linkedin_url:
            continue

        if not linkedin_message:
            continue

        try:

            print(
                f"\nOpening {linkedin_url}"
            )

            open_message_composer(
                page,
                linkedin_url
            )

            send_message(
                page,
                linkedin_message
            )

            df.at[
                index,
                "linkedin_status"
            ] = "sent"

            df.at[
                index,
                "linkedin_sent_at"
            ] = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            save_csv(df)

            print(
                f"✅ Sent row {index}"
            )

            page.wait_for_timeout(
                15000
            )

        except Exception as e:

            print(
                f"❌ Failed row {index}"
            )

            print(e)

            df.at[
                index,
                "linkedin_status"
            ] = "failed"

            df.at[
                index,
                "linkedin_error"
            ] = str(e)

            save_csv(df)

    browser.close()