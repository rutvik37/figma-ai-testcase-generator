import requests
import gspread
import re
import json
import time
import os

from google_auth_oauthlib.flow import InstalledAppFlow
import google.generativeai as genai

# ==========================
# CONFIG
# ==========================

FIGMA_TOKEN = os.getenv("FIGMA_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# ==========================
# FIGMA INPUT
# ==========================

figma_link = input("Paste Figma Link: ")

file_id_match = re.search(r'(?:file|design)/([a-zA-Z0-9]+)', figma_link)

if not file_id_match:
    print("❌ Invalid Figma link")
    exit()

file_id = file_id_match.group(1)

print("⏳ Waiting before API call...")
time.sleep(5)

url = f"https://api.figma.com/v1/files/{file_id}"

headers = {
    "X-Figma-Token": FIGMA_TOKEN
}

# ==========================
# FETCH FIGMA DATA
# ==========================

def fetch_figma():
    for i in range(5):  # more retries
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            return response.json()

        elif response.status_code == 429:
            print("⚠️ Figma Rate limit... retrying in 20 sec")
            time.sleep(20)

        else:
            print("❌ Figma Error:", response.text)
            exit()

    print("❌ Failed after retries")
    exit()

data = fetch_figma()
root = data["document"]

# ==========================
# EXTRACT UI ELEMENTS
# ==========================

print("🔍 Scanning UI elements...")

ui_elements = []

def extract(node):
    if node.get("type") == "TEXT":
        text = node.get("characters", "").strip()

        if (
            len(text) > 2 and len(text) < 50 and
            not re.search(r'\d{2,}', text) and
            "-" not in text
        ):
            ui_elements.append(text)

    for child in node.get("children", []):
        extract(child)

extract(root)

ui_elements = list(set(ui_elements))

# 🔥 LIMIT ELEMENTS (avoid rate limit)
ui_elements = ui_elements[:15]

if not ui_elements:
    print("❌ No UI elements found")
    exit()

print("✅ UI Elements:", ui_elements[:10])

# ==========================
# GEMINI AI CALL
# ==========================

print("🤖 Generating AI testcases...")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")

prompt = f"""
Generate QA test cases from UI elements.

UI:
{ui_elements}

Return ONLY JSON:
[
 {{
  "scenario": "",
  "steps": "",
  "expected": "",
  "priority": "High/Medium/Low",
  "type": "Functional/Validation"
 }}
]
"""

# 🔥 RETRY LOGIC
response_text = None

for attempt in range(3):
    try:
        response = model.generate_content(prompt)
        response_text = response.text
        break

    except Exception as e:
        print(f"⚠️ Attempt {attempt+1} failed:", e)
        time.sleep(10)

if not response_text:
    print("❌ AI failed after retries")
    exit()

print("📄 AI Response received")

# ==========================
# PARSE JSON
# ==========================

try:
    testcases = json.loads(response_text)
except:
    print("❌ JSON parsing failed")
    print(response_text)
    exit()

if not testcases:
    print("❌ No testcases generated")
    exit()

print(f"✅ Generated {len(testcases)} testcases")

# ==========================
# GOOGLE SHEETS
# ==========================

print("📊 Creating Google Sheet...")

flow = InstalledAppFlow.from_client_secrets_file(
    "client_secret.json",
    SCOPES
)

creds = flow.run_local_server(port=0)
gc = gspread.authorize(creds)

spreadsheet = gc.create("AI_QA_TestCases")
worksheet = spreadsheet.sheet1

worksheet.append_row([
    "Test Case ID",
    "Screen",
    "Scenario",
    "Steps",
    "Expected Result",
    "Priority",
    "Type"
])

rows = []
tc_id = 1

for tc in testcases:
    rows.append([
        f"TC{tc_id:04}",
        "AutoDetected",
        tc.get("scenario", ""),
        tc.get("steps", ""),
        tc.get("expected", ""),
        tc.get("priority", ""),
        tc.get("type", "")
    ])
    tc_id += 1

worksheet.append_rows(rows)

print("🎉 SUCCESS!")
print("📎 Sheet URL:", spreadsheet.url)