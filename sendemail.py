import pickle
import base64
import pandas as pd

from datetime import datetime
from googleapiclient.discovery import build

# =====================================
# CONFIG
# =====================================

CSV_FILE = "outreach_messages.csv"
TEST_MODE = True
TEST_ROWS = 1
# =====================================
# GMAIL AUTH
# =====================================

with open("token.pickle", "rb") as token:
    creds = pickle.load(token)

service = build(
    "gmail",
    "v1",
    credentials=creds
)

print("✅ Gmail Connected")

# =====================================
# LOAD CSV
# =====================================

df = pd.read_csv(
    CSV_FILE,
    dtype=str
).fillna("")

if TEST_MODE:
    rows_to_process = df.head(TEST_ROWS)
else:
    rows_to_process = df
# =====================================
# HELPERS
# =====================================

def save_csv():
    df.to_csv(
        CSV_FILE,
        index=False,
        encoding="utf-8-sig"
    )

def now_str():
    return datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

def days_since(date_str):

    if not date_str:
        return 999

    try:

        dt = datetime.strptime(
            date_str,
            "%Y-%m-%d %H:%M:%S"
        )

        return (
            datetime.now() - dt
        ).days

    except:
        return 999

# =====================================
# EMAIL SENDER
# =====================================

def send_email(
    recipient,
    subject,
    body,
    thread_id=None
):

    message = f"""To: {recipient}
Subject: {subject}

{body}
"""

    raw_message = base64.urlsafe_b64encode(
        message.encode("utf-8")
    ).decode("utf-8")

    payload = {
        "raw": raw_message
    }

    if thread_id:
        payload["threadId"] = thread_id

    result = service.users().messages().send(
        userId="me",
        body=payload
    ).execute()

    return result

# =====================================
# REPLY DETECTION
# =====================================

def has_reply(thread_id):

    try:

        thread = service.users().threads().get(
            userId="me",
            id=thread_id
        ).execute()

        messages = thread.get(
            "messages",
            []
        )

        return len(messages) > 1

    except Exception as e:

        print(
            f"Reply check failed -> {thread_id}"
        )

        print(e)

        return False

# =====================================
# STEP 1
# DETECT REPLIES
# =====================================

print("\n🔍 Checking replies...")

for idx, row in rows_to_process.iterrows():

    status = row.get(
        "status",
        ""
    )

    if status not in [
        "SENT",
        "FOLLOWUP1_SENT",
        "FOLLOWUP2_SENT"
    ]:
        continue

    thread_id = row.get(
        "thread_id",
        ""
    )

    if not thread_id:
        continue

    if has_reply(thread_id):

        df.at[idx, "replied"] = "True"

        df.at[idx, "replied_at"] = now_str()

        df.at[idx, "status"] = "REPLIED"

        print(
            f"✅ Reply detected -> {row['email']}"
        )

save_csv()

# =====================================
# STEP 2
# INITIAL SEND
# =====================================

print("\n📧 Sending new emails...")

for idx, row in rows_to_process.iterrows():

    status = row.get(
        "status",
        ""
    )

    if status != "PENDING":
        continue

    recipient = row.get(
        "email",
        ""
    ).strip()

    if (
        not recipient
        or "@"
        not in recipient
    ):
        continue

    try:

        result = send_email(
            recipient,
            row.get(
                "email_subject",
                ""
            ),
            row.get(
                "email_message",
                ""
            )
        )

        df.at[idx, "message_id"] = result["id"]

        df.at[idx, "thread_id"] = result["threadId"]

        df.at[idx, "sent_at"] = now_str()

        df.at[idx, "status"] = "SENT"

        print(
            f"✅ Sent -> {recipient}"
        )

        save_csv()

    except Exception as e:

        print(
            f"❌ Failed -> {recipient}"
        )

        print(e)

# =====================================
# STEP 3
# FOLLOWUP 1
# =====================================

print("\n📨 Followup 1...")

for idx, row in rows_to_process.iterrows():

    if row.get(
        "status",
        ""
    ) != "SENT":
        continue

    if row.get(
        "replied",
        ""
    ) == "True":
        continue

    if days_since(
        row.get(
            "sent_at",
            ""
        )
    ) < 2:
        continue

    try:

        send_email(
            row["email"],
            "Re: " + row["email_subject"],
            row["followup1_message"],
            row["thread_id"]
        )

        df.at[idx, "followup1_sent"] = "True"

        df.at[idx, "followup1_date"] = now_str()

        df.at[idx, "status"] = (
            "FOLLOWUP1_SENT"
        )

        print(
            f"✅ Followup1 -> {row['email']}"
        )

        save_csv()

    except Exception as e:

        print(e)

# =====================================
# STEP 4
# FOLLOWUP 2
# =====================================

print("\n📨 Followup 2...")

for idx, row in rows_to_process.iterrows():

    if row.get(
        "status",
        ""
    ) != "FOLLOWUP1_SENT":
        continue

    if row.get(
        "replied",
        ""
    ) == "True":
        continue

    if days_since(
        row.get(
            "followup1_date",
            ""
        )
    ) < 3:
        continue

    try:

        send_email(
            row["email"],
            "Re: " + row["email_subject"],
            row["followup2_message"],
            row["thread_id"]
        )

        df.at[idx, "followup2_sent"] = "True"

        df.at[idx, "followup2_date"] = now_str()

        df.at[idx, "status"] = (
            "FOLLOWUP2_SENT"
        )

        print(
            f"✅ Followup2 -> {row['email']}"
        )

        save_csv()

    except Exception as e:

        print(e)

# =====================================
# STEP 5
# BREAKUP
# =====================================

print("\n📨 Breakup emails...")

for idx, row in rows_to_process.iterrows():

    if row.get(
        "status",
        ""
    ) != "FOLLOWUP2_SENT":
        continue

    if row.get(
        "replied",
        ""
    ) == "True":
        continue

    if days_since(
        row.get(
            "followup2_date",
            ""
        )
    ) < 4:
        continue

    try:

        send_email(
            row["email"],
            "Re: " + row["email_subject"],
            row["breakup_message"],
            row["thread_id"]
        )

        df.at[idx, "breakup_sent"] = "True"

        df.at[idx, "breakup_date"] = now_str()

        df.at[idx, "status"] = "CLOSED"

        print(
            f"✅ Breakup -> {row['email']}"
        )

        save_csv()

    except Exception as e:

        print(e)

# =====================================
# DONE
# =====================================

print("\n🎉 Outreach Engine Complete")