import os
import json
import pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv
from openai import AzureOpenAI

# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = "company_research.csv"
OUTPUT_FILE = "company_intelligence.csv"
CHECKPOINT_FILE = "intelligence_checkpoint.csv"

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
# GPT EXTRACTION
# =====================================================

def extract_company_intelligence(company, website_content):

    prompt = f"""
You are an information extraction engine.

==================================================
IMPORTANT RULES
==================================================

1. Use ONLY the supplied website_content.

2. Do NOT use prior knowledge.

3. Do NOT infer.

4. Do NOT guess.

5. Do NOT speculate.

6. Do NOT invent information.

7. If information is missing:

Return:

Not Found

8. Every extracted field must be directly
supported by the supplied research.

==================================================
FIELDS
==================================================

industry

company_summary

products_services

target_customers

technology_stack

funding_information

recent_news

hiring_signals

growth_signals

partnerships

competitive_advantage

trigger_events

pain_points

personalization_angle

==================================================
FIELD DEFINITIONS
==================================================

industry:
Industry explicitly mentioned.

company_summary:
2-3 sentence factual company description.

products_services:
Products, solutions, offerings.

target_customers:
Who the company serves.

technology_stack:
Platforms, technology, systems, patents.

funding_information:
Funding, investors, accelerators.

recent_news:
Announcements, launches, expansions.

hiring_signals:
Open roles, hiring activity.

growth_signals:
Expansion, new markets, scaling.

partnerships:
Partners, integrations, ecosystem.

competitive_advantage:
Unique strengths explicitly mentioned.

trigger_events:
Recent events useful for outreach.

pain_points:
Business problems the company is solving.
DO NOT INVENT NEW PAIN POINTS.

personalization_angle:
ONE outreach angle based ONLY on:
- growth signals
- hiring signals
- funding
- partnerships
- launches
- expansion

Maximum 2 sentences.

==================================================
OUTPUT FORMAT
==================================================

Return ONLY valid JSON.

Use this structure:

{{
  "industry": {{
      "value": "",
      "evidence": ""
  }},
  "company_summary": {{
      "value": "",
      "evidence": ""
  }},
  "products_services": {{
      "value": "",
      "evidence": ""
  }},
  "target_customers": {{
      "value": "",
      "evidence": ""
  }},
  "technology_stack": {{
      "value": "",
      "evidence": ""
  }},
  "funding_information": {{
      "value": "",
      "evidence": ""
  }},
  "recent_news": {{
      "value": "",
      "evidence": ""
  }},
  "hiring_signals": {{
      "value": "",
      "evidence": ""
  }},
  "growth_signals": {{
      "value": "",
      "evidence": ""
  }},
  "partnerships": {{
      "value": "",
      "evidence": ""
  }},
  "competitive_advantage": {{
      "value": "",
      "evidence": ""
  }},
  "trigger_events": {{
      "value": "",
      "evidence": ""
  }},
  "pain_points": {{
      "value": "",
      "evidence": ""
  }},
  "personalization_angle": {{
      "value": "",
      "evidence": ""
  }}
}}

==================================================
COMPANY
==================================================

{company}

==================================================
WEBSITE CONTENT
==================================================

{website_content[:120000]}
"""

    try:

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content":
                    "You are an evidence-based information extraction engine."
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

        return json.loads(json_text)

    except Exception as e:

        print(f"EXTRACTION FAILED: {company}")
        print(e)

        return {}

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

    company = str(row.get("company", "")).strip()

    website_content = str(
        row.get("website_content", "")
    )

    print("\n================================")
    print(f"Extracting: {company}")
    print("================================")

    intelligence = extract_company_intelligence(
        company,
        website_content
    )

    result = {

        # ---------------------------------
        # Preserve Lead Data
        # ---------------------------------

        "first_name":
            row.get("first_name", ""),

        "last_name":
            row.get("last_name", ""),

        "email":
            row.get("email", ""),

        "linkedin_url":
            row.get("linkedin_url", ""),

        "designation":
            row.get("designation", ""),

        "company":
            row.get("company", ""),

        "website":
            row.get("website", ""),

        # ---------------------------------
        # Intelligence
        # ---------------------------------

        "industry":
            intelligence.get("industry", {}).get("value", "Not Found"),

        "industry_evidence":
            intelligence.get("industry", {}).get("evidence", "Not Found"),

        "company_summary":
            intelligence.get("company_summary", {}).get("value", "Not Found"),

        "company_summary_evidence":
            intelligence.get("company_summary", {}).get("evidence", "Not Found"),

        "products_services":
            intelligence.get("products_services", {}).get("value", "Not Found"),

        "products_services_evidence":
            intelligence.get("products_services", {}).get("evidence", "Not Found"),

        "target_customers":
            intelligence.get("target_customers", {}).get("value", "Not Found"),

        "target_customers_evidence":
            intelligence.get("target_customers", {}).get("evidence", "Not Found"),

        "technology_stack":
            intelligence.get("technology_stack", {}).get("value", "Not Found"),

        "technology_stack_evidence":
            intelligence.get("technology_stack", {}).get("evidence", "Not Found"),

        "funding_information":
            intelligence.get("funding_information", {}).get("value", "Not Found"),

        "funding_information_evidence":
            intelligence.get("funding_information", {}).get("evidence", "Not Found"),

        "recent_news":
            intelligence.get("recent_news", {}).get("value", "Not Found"),

        "recent_news_evidence":
            intelligence.get("recent_news", {}).get("evidence", "Not Found"),

        "hiring_signals":
            intelligence.get("hiring_signals", {}).get("value", "Not Found"),

        "hiring_signals_evidence":
            intelligence.get("hiring_signals", {}).get("evidence", "Not Found"),

        "growth_signals":
            intelligence.get("growth_signals", {}).get("value", "Not Found"),

        "growth_signals_evidence":
            intelligence.get("growth_signals", {}).get("evidence", "Not Found"),

        "partnerships":
            intelligence.get("partnerships", {}).get("value", "Not Found"),

        "partnerships_evidence":
            intelligence.get("partnerships", {}).get("evidence", "Not Found"),

        "competitive_advantage":
            intelligence.get("competitive_advantage", {}).get("value", "Not Found"),

        "competitive_advantage_evidence":
            intelligence.get("competitive_advantage", {}).get("evidence", "Not Found"),

        "trigger_events":
            intelligence.get("trigger_events", {}).get("value", "Not Found"),

        "trigger_events_evidence":
            intelligence.get("trigger_events", {}).get("evidence", "Not Found"),

        "pain_points":
            intelligence.get("pain_points", {}).get("value", "Not Found"),

        "pain_points_evidence":
            intelligence.get("pain_points", {}).get("evidence", "Not Found"),

        "personalization_angle":
            intelligence.get("personalization_angle", {}).get("value", "Not Found"),

        "personalization_angle_evidence":
            intelligence.get("personalization_angle", {}).get("evidence", "Not Found")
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