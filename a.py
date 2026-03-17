import requests
import gspread
import re
import json
import time
import os

from dotenv import load_dotenv
load_dotenv()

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

file_match = re.search(r'(?:file|design)/([a-zA-Z0-9]+)', figma_link)
node_match = re.search(r'node-id=([\d\-]+)', figma_link)

if not file_match:
    print("❌ Invalid Figma link")
    exit()

file_id = file_match.group(1)
node_id = node_match.group(1).replace("-", ":") if node_match else None

print(f"✅ File ID: {file_id}")
print(f"✅ Node ID: {node_id}")

url = f"https://api.figma.com/v1/files/{file_id}"

headers = {
    "X-Figma-Token": FIGMA_TOKEN,
    "User-Agent": "Mozilla/5.0"
}

# ==========================
# FETCH FIGMA DATA (SAFE)
# ==========================

print("⏳ Fetching Figma data...")
time.sleep(2)

try:
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        root = data["document"]

    elif response.status_code == 429:
        print("⚠️ Rate limit hit → using fallback data")
        root = {"children": []}

    else:
        print("❌ Figma Error:", response.text)
        root = {"children": []}

except Exception as e:
    print("❌ Network Error:", e)
    root = {"children": []}

# ==========================
# FIND NODE
# ==========================

def find_node(node, target_id):
    if not target_id:
        return node

    if node.get("id") == target_id:
        return node

    for child in node.get("children", []):
        result = find_node(child, target_id)
        if result:
            return result

    return None

target_root = find_node(root, node_id) or root

# ==========================
# EXTRACT UI ELEMENTS
# ==========================

print("🔍 Extracting UI elements...")

ui_elements = []

def extract(node):
    if node.get("type") == "TEXT":
        text = node.get("characters", "").strip()

        if 2 < len(text) < 50:
            ui_elements.append(text)

    for child in node.get("children", []):
        extract(child)

extract(target_root)

ui_elements = list(set(ui_elements))[:20]

print(f"✅ UI Elements Found: {len(ui_elements)}")

# fallback if empty
if not ui_elements:
    ui_elements = ["Login", "Signup", "Email field", "Password field", "Submit button"]

# ==========================
# GEMINI AI CALL
# ==========================

print("🤖 Generating test cases...")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")

prompt = f"""
Generate professional QA test cases.

UI Elements:
{ui_elements}

Return ONLY valid JSON:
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

response_text = None

for i in range(3):
    try:
        res = model.generate_content(prompt)
        response_text = res.text
        break
    except Exception as e:
        print(f"⚠️ Gemini retry {i+1}: {e}")
        time.sleep(5)

if not response_text:
    print("❌ AI failed → using fallback testcases")
    testcases = [
        {
            "scenario": "Login with valid credentials",
            "steps": "Enter email and password and click login",
            "expected": "User logged in successfully",
            "priority": "High",
            "type": "Functional"
        }
    ]
else:
    try:
        cleaned = response_text.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]

        testcases = json.loads(cleaned)

    except Exception as e:
        print("⚠️ JSON parsing failed → using fallback")
        testcases = [
            {
                "scenario": "Basic UI validation",
                "steps": "Open screen and verify elements",
                "expected": "UI should load correctly",
                "priority": "Medium",
                "type": "Functional"
            }
        ]

print(f"✅ Testcases Generated: {len(testcases)}")

# ==========================
# GOOGLE SHEETS
# ==========================

print("📊 Writing to Google Sheet...")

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
for i, tc in enumerate(testcases, 1):
    rows.append([
        f"TC{i:03}",
        "Auto",
        tc.get("scenario", ""),
        tc.get("steps", ""),
        tc.get("expected", ""),
        tc.get("priority", ""),
        tc.get("type", "")
    ])

worksheet.append_rows(rows)

print("🎉 SUCCESS!")
print("📎 Sheet URL:", spreadsheet.url)