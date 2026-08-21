import os
import json
import pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv
from openai import AzureOpenAI

# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = "company_intelligence.csv"
OUTPUT_FILE = "outreach_messages.csv"
CHECKPOINT_FILE = "outreach_checkpoint.csv"

TEST_MODE = True
TEST_ROWS = 5

API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4.1-mini"

# =====================================================
# LOAD ENV
# =====================================================

load_dotenv()

AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")

if not AZURE_API_KEY:
    raise ValueError("AZURE_OPENAI_API_KEY missing")

if not AZURE_ENDPOINT:
    raise ValueError("AZURE_OPENAI_ENDPOINT missing")

# =====================================================
# CLIENT
# =====================================================

client = AzureOpenAI(
    api_key=AZURE_API_KEY,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=API_VERSION
)
# =====================================================
# TEXT CLEANUP
# =====================================================

def normalize_quotes(text):
    if not isinstance(text, str):
        return text

    return (
        text.replace("\u2018", "'")   # left single quote
            .replace("\u2019", "'")   # right single quote
            .replace("\u201C", '"')   # left double quote
            .replace("\u201D", '"')   # right double quote
    )
# =====================================================
# OUTREACH GENERATION
# =====================================================

def generate_outreach(row):

    prompt = f"""
You are a world-class B2B outbound strategist working for GrowGTM.

==================================================
ABOUT GROWGTM
==================================================

GrowGTM is an AI-powered revenue team.

We help companies:

- identify ideal customers
- generate pipeline
- run personalized outreach
- book meetings
- improve conversion
- manage pipeline
- improve retention

without needing a large in-house sales team.

GrowGTM is NOT a lead generation agency.

GrowGTM replaces a significant part of the revenue
function through AI agents.

==================================================
PROSPECT
==================================================

First Name:
{row.get('first_name','')}

Role:
{row.get('designation','')}

Company:
{row.get('company','')}

==================================================
COMPANY INTELLIGENCE
==================================================

Industry:
{row.get('industry','')}

Company Summary:
{row.get('company_summary','')}

Products:
{row.get('products_services','')}

Target Customers:
{row.get('target_customers','')}

Technology:
{row.get('technology_stack','')}

Funding:
{row.get('funding_information','')}

Recent News:
{row.get('recent_news','')}

Hiring Signals:
{row.get('hiring_signals','')}

Growth Signals:
{row.get('growth_signals','')}

Partnerships:
{row.get('partnerships','')}

Competitive Advantage:
{row.get('competitive_advantage','')}

Trigger Events:
{row.get('trigger_events','')}

Pain Points:
{row.get('pain_points','')}

Personalization Angle:
{row.get('personalization_angle','')}

==================================================
IMPORTANT RULES
==================================================

Use ONLY supplied intelligence.

Do NOT invent facts.

Do NOT invent funding.

Do NOT invent customers.

Do NOT invent partnerships.

Do NOT invent news.

Do NOT make assumptions.
Use only standard ASCII characters.

Do NOT use:
‘ ’ “ ”

Always use:
' "

Replace all smart quotes with plain ASCII quotes.
==================================================
MESSAGE PHILOSOPHY
==================================================

The prospect should feel:

"These people understand a problem we are likely
facing and may be able to help solve it."

Do NOT hard sell.

Do NOT immediately ask for a demo.

Do NOT sound like a generic SDR.

Use:

Observation
→ Business implication
→ GrowGTM relevance
→ Soft question

==================================================
LINKEDIN MESSAGE
==================================================

Requirements:

- 90-130 words
- Mention something specific
- Reference growth, hiring or trigger event
- Sound human
- End with a question

==================================================
EMAIL SUBJECT
==================================================

Requirements:

- Less than 10 words
- Curiosity-driven
- Specific

==================================================
EMAIL MESSAGE
==================================================

Requirements:

- 120-180 words
- Personalized opener
- Business implication
- GrowGTM relevance
- Soft CTA

==================================================
CALL SCRIPT
==================================================

Format:

Opening:

Research Observation:

Discovery Questions:
(4)

Likely Bottleneck:

GrowGTM Relevance:

CTA:

==================================================
OUTPUT
==================================================
==================================================
FOLLOW-UP 1
==================================================

Sent 2 days later.

Requirements:

- 60-100 words
- Continue naturally from the first email
- Do not repeat the same content
- Add one new insight
- End with a soft question

==================================================
FOLLOW-UP 2
==================================================

Sent 5 days later.

Requirements:

- 60-100 words
- Different angle
- Mention an operational or GTM bottleneck
- End with a soft question

==================================================
BREAKUP EMAIL
==================================================

Sent 9 days later.

Requirements:

- 40-80 words
- Respectful
- Low pressure
- Close the loop professionally

Return ONLY valid JSON.

{{
    "linkedin_message":"",
    "email_subject":"",
    "email_message":"",
    "followup1_message":"",
    "followup2_message":"",
    "breakup_message":"",
    "call_transcript":""
    }}
"""

    try:

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            temperature=0.7,
            messages=[
                {
                    "role": "system",
                    "content":
                    "You are an elite revenue strategist specializing in personalized B2B outreach."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        text = response.choices[0].message.content

        start = text.find("{")
        end = text.rfind("}") + 1

        json_text = text[start:end]

        data = json.loads(json_text)

        for key, value in data.items():
            if isinstance(value, str):
                data[key] = normalize_quotes(value)

        return data

    except Exception as e:

        print(f"FAILED: {row.get('company','')}")
        print(e)

        return {
    "linkedin_message":"",
    "email_subject":"",
    "email_message":"",
    "followup1_message":"",
    "followup2_message":"",
    "breakup_message":"",
    "call_transcript":""
    }

# =====================================================
# LOAD INPUT
# =====================================================

df = pd.read_csv(INPUT_FILE)

if TEST_MODE:
    df = df.head(TEST_ROWS)

results = []

# =====================================================
# PROCESS
# =====================================================

for _, row in tqdm(df.iterrows(), total=len(df)):

    company = row.get("company", "")

    print("\n================================")
    print(f"Generating: {company}")
    print("================================")

    outreach = generate_outreach(row)

    result = result = {

    # CONTACT DATA

    "first_name": row.get("first_name", ""),
    "last_name": row.get("last_name", ""),
    "email": row.get("email", ""),
    "linkedin_url": row.get("linkedin_url", ""),
    "designation": row.get("designation", ""),
    "company": row.get("company", ""),
    "website": row.get("website", ""),

    # OUTREACH

    "linkedin_message":
        outreach.get("linkedin_message", ""),

    "email_subject":
        outreach.get("email_subject", ""),

    "email_message":
        outreach.get("email_message", ""),

    "followup1_message":
        outreach.get("followup1_message", ""),

    "followup2_message":
        outreach.get("followup2_message", ""),

    "breakup_message":
        outreach.get("breakup_message", ""),

    "call_transcript":
        outreach.get("call_transcript", ""),

    # TRACKING FIELDS

    "thread_id": "",
    "sent_at": "",
    "message_id": "",
    "followup1_sent": False,
    "followup1_date": "",

    "followup2_sent": False,
    "followup2_date": "",

    "breakup_sent": False,
    "breakup_date": "",

    "replied": False,
    "replied_at": "",

    "status": "PENDING",
    "linkedin_status": "PENDING",
    "linkedin_sent_at": "",
    "linkedin_error": ""
}
    results.append(result)

    pd.DataFrame(results).to_csv(
        CHECKPOINT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

# =====================================================
# SAVE
# =====================================================

output_df = pd.DataFrame(results)

output_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nDONE")
print(f"Generated: {OUTPUT_FILE}")