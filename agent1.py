import os
import pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv
from exa_py import Exa
from openai import AzureOpenAI

# =====================================================
# CONFIG
# =====================================================

INPUT_FILE = "input.xlsx"
OUTPUT_FILE = "company_research.csv"
CHECKPOINT_FILE = "research_checkpoint.csv"

TEST_MODE = True
TEST_ROWS = 5

API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4.1-mini"

MAX_RESULTS_PER_QUERY = 5
MAX_TEXT_PER_RESULT = 3000

RESEARCH_QUERIES = [
    "{company} company overview",
    "{company} products services",
    "{company} solutions platform",
    "{company} customers case studies",
    "{company} industries served",
    "{company} founder leadership",
    "{company} executive team",
    "{company} partnerships",
    "{company} integrations",
    "{company} funding investors",
    "{company} careers hiring",
    "{company} recent news",
    "{company} expansion growth",
    "{company} technology platform",
    "{company} reviews testimonials"
]

# =====================================================
# LOAD ENV
# =====================================================

load_dotenv()

EXA_API_KEY = os.getenv("EXA_API_KEY")

AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")

if not EXA_API_KEY:
    raise ValueError("EXA_API_KEY missing")

if not AZURE_API_KEY:
    raise ValueError("AZURE_OPENAI_API_KEY missing")

if not AZURE_ENDPOINT:
    raise ValueError("AZURE_OPENAI_ENDPOINT missing")

# =====================================================
# CLIENTS
# =====================================================

exa = Exa(api_key=EXA_API_KEY)

client = AzureOpenAI(
    api_key=AZURE_API_KEY,
    azure_endpoint=AZURE_ENDPOINT,
    api_version=API_VERSION
)

# =====================================================
# HELPERS
# =====================================================

def safe_text(text):
    if not text:
        return ""

    text = str(text)

    return text[:MAX_TEXT_PER_RESULT]


def run_exa_research(company):

    evidence_blocks = []
    source_urls = set()

    for query_template in RESEARCH_QUERIES:

        query = query_template.format(company=company)

        try:

            result = exa.search_and_contents(
                query,
                num_results=MAX_RESULTS_PER_QUERY,
                text=True
            )

            for item in result.results:

                title = getattr(item, "title", "")
                url = getattr(item, "url", "")
                text = safe_text(
                    getattr(item, "text", "")
                )

                if url:
                    source_urls.add(url)

                evidence_blocks.append(
                    f"""
QUERY:
{query}

TITLE:
{title}

URL:
{url}

CONTENT:
{text}
"""
                )

        except Exception as e:

            print(f"EXA FAILED: {query}")
            print(e)

    return (
        "\n\n".join(evidence_blocks),
        sorted(source_urls)
    )


def generate_dossier(company, evidence, urls):

    prompt = f"""
You are a company research compiler.

IMPORTANT RULES

1. Use ONLY the supplied evidence.

2. Do NOT use prior knowledge.

3. Do NOT infer.

4. Do NOT guess.

5. Do NOT speculate.

6. If information is missing:

Write:

Not Found

7. Every statement must be directly
supported by supplied evidence.

==================================================
COMPANY
==================================================

{company}

==================================================
RESEARCH EVIDENCE
==================================================

{evidence[:100000]}

==================================================
OUTPUT FORMAT
==================================================

COMPANY OVERVIEW

PRODUCTS & SERVICES

CUSTOMERS & INDUSTRIES

LEADERSHIP & FOUNDERS

TECHNOLOGY & PLATFORM

PARTNERSHIPS & INTEGRATIONS

FUNDING & INVESTORS

HIRING SIGNALS

GROWTH SIGNALS

RECENT NEWS

CUSTOMER TESTIMONIALS / CASE STUDIES

BUSINESS CHALLENGES

SOURCES

Include source URLs where possible.

Do not invent information.
"""

    try:

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content":
                    "You are an evidence-based company research analyst."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:

        print(f"DOSSIER FAILED: {company}")
        print(e)

        return "Research generation failed."


# =====================================================
# LOAD INPUT
# =====================================================

df = pd.read_excel(INPUT_FILE)

if TEST_MODE:
    df = df.head(TEST_ROWS)

results = []

# =====================================================
# PROCESS
# =====================================================

for _, row in tqdm(df.iterrows(), total=len(df)):

    first_name = str(
        row.get("First Name", "")
    ).strip()

    last_name = str(
        row.get("Last Name", "")
    ).strip()

    email = str(
        row.get("Email", "")
    ).strip()

    linkedin_url = str(
        row.get("Person Linkedin Url", "")
    ).strip()

    designation = str(
        row.get("Title", "")
    ).strip()

    company = str(
        row.get("Company Name", "")
    ).strip()

    website = str(
        row.get("Website", "")
    ).strip()

    print("\n================================")
    print(company)
    print("================================")

    evidence, urls = run_exa_research(company)

    dossier = generate_dossier(
        company,
        evidence,
        urls
    )

    result = {

        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "linkedin_url": linkedin_url,
        "designation": designation,

        "company": company,
        "website": website,

        "website_content": dossier,

        "source_urls": " | ".join(urls),

        "research_word_count":
            len(dossier.split())
    }

    results.append(result)

    pd.DataFrame(results).to_csv(
        CHECKPOINT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

# =====================================================
# SAVE FINAL
# =====================================================

output_df = pd.DataFrame(results)

output_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nDONE")
print(f"Generated: {OUTPUT_FILE}")