# Brochure Extractor — Windows Setup Guide

---

## HOW TO USE THIS GUIDE

This guide is written for Windows users setting up the Brochure Extractor project from scratch. Every step assumes a completely fresh laptop with nothing pre-installed. Follow every step in order — do not skip any. If something goes wrong, go to the **Troubleshooting** section at the bottom.

If you are stuck, you can paste any section of this guide into an AI assistant (ChatGPT, Claude, Gemini, etc.) and describe your error — the AI will be able to help you because this guide contains all the context it needs.

---

## WHAT THIS PROJECT DOES

You upload a product catalogue PDF (lighting, furniture, pipes, toys, or any other product type). The program reads every page, uses a trained AI model to find product pages, extracts all product data using a language model, and gives you a structured Excel file with all the product information — one row per product, one column per specification.

---

## WHAT YOU NEED BEFORE STARTING

- A Windows laptop or PC (Windows 10 or 11)
- An internet connection
- A Groq API key (provided by your instructor — ask if you don't have it)
- About 30–60 minutes for the full setup

---

## STEP 1 — CHECK IF PYTHON IS ALREADY INSTALLED

Open Command Prompt:
- Press `Windows key + R`
- Type `cmd`
- Press Enter

In the Command Prompt window, type this and press Enter:
```
python --version
```

**If you see something like `Python 3.10.x`, `Python 3.11.x`, or `Python 3.12.x`** — Python is already installed and you can skip to Step 3.

**If you see `Python 3.9.x` or lower** — your Python version is too old. Continue to Step 2.

**If you see `'python' is not recognized`** — Python is not installed. Continue to Step 2.

---

## STEP 2 — INSTALL PYTHON

1. Open your browser and go to: https://www.python.org/downloads/
2. Click the big yellow **Download Python** button (it will download the latest 3.x version)
3. Run the downloaded installer
4. **IMPORTANT:** On the first screen of the installer, check the box that says **"Add Python to PATH"** — this is critical, do not skip it
5. Click **Install Now**
6. Wait for installation to finish, then click **Close**

Verify the installation worked — open a new Command Prompt window (close the old one first) and run:
```
python --version
```
You should now see `Python 3.10.x` or higher.

---

## STEP 3 — CHECK IF GIT IS ALREADY INSTALLED

In Command Prompt, run:
```
git --version
```

**If you see something like `git version 2.x.x`** — Git is installed, skip to Step 5.

**If you see `'git' is not recognized`** — continue to Step 4.

---

## STEP 4 — INSTALL GIT

1. Go to: https://git-scm.com/download/win
2. The download should start automatically — if not, click the link for the 64-bit installer
3. Run the installer
4. Click **Next** through all the screens — the default options are all fine
5. Click **Install**, then **Finish**

Verify by opening a new Command Prompt and running:
```
git --version
```
You should see a version number.

---

## STEP 5 — INSTALL TESSERACT OCR

Tesseract is the OCR engine used to read text from scanned PDF pages. It must be installed separately.

1. Go to: https://github.com/UB-Mannheim/tesseract/wiki
2. Under **The latest installers are** click the link that says **tesseract-ocr-w64-setup-5.x.x.exe** (the 64-bit version)
3. Run the downloaded installer
4. Click **Next** through all screens — use the default installation path which should be `C:\Program Files\Tesseract-OCR\`
5. **Important:** On the components screen, make sure **English** language data is checked
6. Click **Install**, then **Finish**

Verify by opening a new Command Prompt and running:
```
"C:\Program Files\Tesseract-OCR\tesseract.exe" --version
```
You should see `tesseract 5.x.x`.

---

## STEP 6 — DOWNLOAD THE PROJECT

Choose a folder where you want to keep the project. A good place is your Documents folder.

In Command Prompt, navigate to Documents:
```
cd %USERPROFILE%\Documents
```

Download the project from GitHub:
```
git clone https://github.com/kenkao05/brochure-extractor.git
```

This will create a folder called `brochure-extractor` inside your Documents folder.

Navigate into the project folder:
```
cd brochure-extractor
```

---

## STEP 7 — ADD YOUR GROQ API KEY

The project uses Groq's free AI API to extract product data from PDF pages. You need an API key to use it.

**If you already have a key provided by your instructor:**

1. Open File Explorer and go to: `Documents\brochure-extractor`
2. Find the file called `config.py` — right-click it and open with Notepad
3. Find this line near the top:
   ```
   GROQ_API_KEY = "YOUR_KEY_HERE"
   ```
4. Replace `YOUR_KEY_HERE` with the key your instructor gave you — keep the quotes
5. Save the file (`Ctrl + S`) and close Notepad

**If you do not have a key yet:**

1. Go to: https://console.groq.com
2. Sign up with any Google account — it is free, no credit card needed
3. Click **API Keys** in the left sidebar
4. Click **Create API Key**
5. Copy the key (it starts with `gsk_`)
6. Follow steps 1–5 above to paste it into `config.py`

---

## STEP 8 — SET UP THE PROJECT

In Command Prompt, make sure you are inside the project folder (you should see `brochure-extractor` at the end of the path). If not, run:
```
cd %USERPROFILE%\Documents\brochure-extractor
```

Now run the startup script. This will automatically create a virtual environment, install all required packages, and start the server:
```
start.bat
```

The first time you run this, it will take **5–10 minutes** to download and install all packages. You will see a lot of text scrolling — this is normal. Wait until it finishes.

When setup is complete you will see:
```
Starting Brochure Extractor at http://localhost:5000
```

**Do not close this Command Prompt window** — it must stay open while you use the project.

---

## STEP 9 — OPEN THE APP

Open any modern browser (Chrome, Firefox, Edge, Brave, etc.) and go to:
```
http://localhost:5000
```

You should see the Brochure Extractor interface with a drag-and-drop area for uploading PDFs.

---

## STEP 10 — USE THE APP

1. Click the upload area or drag a product catalogue PDF onto it
2. Click **Extract Products**
3. Watch the progress log — it shows each page being classified and sent to the AI
4. When processing is complete, a download button appears
5. Click the download button to get your Excel file

The Excel file will have one row per product and one column per specification found in the brochure. Different brochures produce different columns depending on what data they contain.

---

## STEP 11 — STOPPING AND RESTARTING THE SERVER

**To stop:** Go to the Command Prompt window running the server and press `Ctrl + C`

**To start again later:** Open Command Prompt, navigate to the project folder, and run `start.bat` again:
```
cd %USERPROFILE%\Documents\brochure-extractor
start.bat
```

The second time you run it, startup will be much faster (under 10 seconds) because packages are already installed.

---

## TROUBLESHOOTING

### `'python' is not recognized as an internal or external command`
Python is not installed or was not added to PATH.
- Reinstall Python from https://www.python.org/downloads/
- Make sure you check **"Add Python to PATH"** during installation
- After installing, open a **new** Command Prompt window and try again

### `'git' is not recognized as an internal or external command`
Git is not installed.
- Install Git from https://git-scm.com/download/win
- Open a **new** Command Prompt window after installing and try again

### `start.bat is not recognized` or `cannot find the file`
You are not in the right folder.
- Run: `cd %USERPROFILE%\Documents\brochure-extractor`
- Then run `start.bat` again
- Verify the file exists by running: `dir start.bat`

### The server starts but the browser shows `This site can't be reached`
- Make sure you typed `http://localhost:5000` exactly — not `https://`
- Make sure the Command Prompt window running the server is still open
- Try using a different browser

### `ModuleNotFoundError` when starting
A package failed to install. Run this manually:
```
.venv\Scripts\pip install -r requirements.txt
```
Then run `start.bat` again.

### `TesseractNotFoundError` when processing a PDF
Tesseract is not installed or is installed in the wrong location.
- Verify Tesseract is installed at: `C:\Program Files\Tesseract-OCR\tesseract.exe`
- If it is installed somewhere else, open `config.py` in Notepad and update this line to match your actual path:
  ```
  TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
  ```

### `AuthenticationError` or `Invalid API Key`
Your Groq API key is wrong or missing.
- Open `config.py` in Notepad
- Check that `GROQ_API_KEY = "your_actual_key"` has the real key with no extra spaces
- Make sure the key starts with `gsk_`
- Get a new key from https://console.groq.com if needed

### Processing takes very long and most pages fail
You have hit Groq's free tier rate limit.
- The free tier allows a limited number of requests per minute and per day
- Wait a few minutes and try again with a smaller PDF first
- If it fails every day, go to https://console.groq.com and check your usage under **Settings → Limits**
- The daily limit resets at midnight UTC

### Only a few products appear in the Excel even though the PDF has many pages
Two possible causes:
1. **Rate limiting** — see the troubleshooting entry above
2. **Pages being filtered out** — the AI classifier is skipping pages it thinks are not product pages. This is normal for catalogue covers, table of contents, and brand pages. Check the progress log in the browser to see how many pages were classified as product vs skipped.

### The Excel file downloads but opens blank
- Make sure you open it with Microsoft Excel or LibreOffice Calc
- Do not try to open it directly in the browser
- Check that the progress log showed at least some products being extracted before the download appeared

### `Permission denied` when running start.bat
- Right-click `start.bat` and select **Run as administrator**

### `pip` is slow or times out during package installation
Your internet connection may be slow. The largest package (TensorFlow) is about 600MB.
- Wait and let it finish — do not close the window
- If it fails partway through, just run `start.bat` again — it will resume from where it left off

---

## PROJECT FILE OVERVIEW (for reference)

```
brochure-extractor/
│
├── app.py              — Main server file. Do not edit.
├── config.py           — Configuration. Edit this to add your API key.
├── requirements.txt    — List of Python packages needed.
├── start.bat           — Windows startup script. Double-click or run in cmd.
├── start.sh            — Linux startup script. Ignore on Windows.
│
├── frontend/
│   └── index.html      — The web interface you see in the browser.
│
├── pipeline/           — The processing pipeline. Do not edit.
│   ├── pdf_reader.py
│   ├── page_classifier.py
│   ├── ocr_handler.py
│   ├── llm_extractor.py
│   ├── field_mapper.py
│   └── excel_writer.py
│
├── models/
│   └── page_classifier.h5   — Trained AI model for page classification.
│
├── uploads/            — Temporary storage during processing. Auto-managed.
└── outputs/            — Your generated Excel files are saved here.
```

---

## END OF SETUP GUIDE
