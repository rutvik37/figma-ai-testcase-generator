# Figma AI Testcase Generator

Automatically generate **QA test cases from Figma designs** and export them directly into **Google Sheets**.

This tool reads UI screens from a Figma file using the Figma API and generates structured QA test cases based on detected screens and UI components.

---

# 🚀 Features

✔ Extracts screens directly from Figma design files
✔ Automatically detects UI components (buttons, inputs, dropdowns, etc.)
✔ Generates realistic QA test cases
✔ Automatically exports test cases to Google Sheets
✔ Handles large Figma files with hundreds of screens
✔ Smart page detection logic (Final Design → Design → Full File)

---

# 🧠 How It Works

The tool follows this workflow:

```
Figma File
     ↓
Figma API
     ↓
Screen Detection
     ↓
Component Detection
     ↓
Test Case Generation
     ↓
Google Sheets Export
```

The script analyzes Figma JSON data and generates structured test cases for QA testing.

---

# 📦 Project Structure

```
figma-ai-testcases/
│
├── a.py                # Main script
├── client_secret.json  # Google OAuth credentials
├── README.md           # Project documentation
```

---

# ⚙️ Requirements

Install Python dependencies:

```bash
pip install requests
pip install gspread
pip install google-auth-oauthlib
```

---

# 🔑 Setup Guide

## 1️⃣ Get Figma API Token

Open:

https://www.figma.com/developers/api

Steps:

1. Go to **Account Settings**
2. Scroll to **Personal Access Tokens**
3. Generate a new token
4. Copy the token

Add it in `a.py`:

```
FIGMA_TOKEN = "YOUR_FIGMA_TOKEN"
```

---

## 2️⃣ Enable Google Sheets API

Go to Google Cloud Console:

https://console.cloud.google.com

Steps:

1. Create a new project
2. Enable **Google Sheets API**
3. Enable **Google Drive API**
4. Create **OAuth credentials**
5. Download the credentials file

Rename it to:

```
client_secret.json
```

Place it in the project folder.

---

# ▶️ Running the Script

Run the script:

```bash
python3 a.py
```

You will be asked to enter your **Figma File ID**.

Example:

```
https://www.figma.com/design/abc123/MyApp
```

File ID =

```
abc123
```

---

# 📊 Output Example

The script automatically creates a Google Sheet like:

| Test Case ID | Screen | Scenario                          | Steps               | Expected Result  |
| ------------ | ------ | --------------------------------- | ------------------- | ---------------- |
| TC0001       | Login  | Verify Login screen loads         | Open login screen   | Screen loads     |
| TC0002       | Login  | Verify email validation           | Enter invalid email | Error message    |
| TC0003       | Login  | Verify password visibility toggle | Click eye icon      | Password visible |

---

# 🧩 Screen Detection Logic

The script detects screens using this priority:

```
1️⃣ Page named "Final Design"
2️⃣ Any page containing "Design"
3️⃣ Entire Figma file
```

This ensures **testcases are always generated** even if the design structure changes.

---

# 🔍 UI Component Detection

The script scans screen elements and detects:

| UI Element | Generated Testcases        |
| ---------- | -------------------------- |
| Button     | Button click functionality |
| Search     | Search functionality       |
| Password   | Password visibility toggle |
| Email      | Email validation           |
| Dropdown   | Dropdown selection         |
| OTP        | OTP validation             |
| Toggle     | Toggle state change        |
| Checkbox   | Checkbox selection         |

---

# 📈 Example Output Size

| Screens | Testcases Generated |
| ------- | ------------------- |
| 20      | ~200                |
| 50      | ~500                |
| 100     | ~1000               |
| 500     | ~5000               |

---

# 🧪 Generated Test Case Types

The generator creates multiple QA scenarios:

• Positive tests
• Negative tests
• UI validation tests
• API interaction tests
• Security tests
• Edge cases

---

# 🔐 Security

Your tokens are used locally only:

```
Figma Token → API access
Google OAuth → Sheets access
```

No external servers store your credentials.

---

# 💡 Use Cases

This tool is useful for:

QA Engineers
Automation Testers
Product Teams
Test Managers

It can instantly generate thousands of test cases from design prototypes.

---

# 🛠 Future Improvements

Planned upgrades:

• AI-generated advanced test cases
• Flow-based test generation
• Playwright automation skeleton generation
• Jira / TestRail integration
• Module-wise test case grouping
• Test case prioritization

---

# 👨‍💻 Author

Created for QA automation workflows.

Ideal for testers working with:

Figma → QA → Automation pipelines.

---

# ⭐ Example Workflow

```
Designer creates Figma screens
        ↓
QA runs script
        ↓
Test cases generated automatically
        ↓
Google Sheet ready for testing
```

---

# 📜 License

Open-source project for educational and testing purposes.

---
