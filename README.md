# Sentinel Shield MVP (Hackathon)

## Backend (Flask)
1. Create venv and install deps (Windows PowerShell):
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   # If torch missing on Windows:
   # pip install torch --index-url https://download.pytorch.org/whl/cpu
   ```
2. Run the API:
   ```powershell
   python app.py
   ```
3. Health check at `http://127.0.0.1:5000/health`.

## Expose via ngrok
1. Install ngrok and login.
2. Start tunnel:
   ```powershell
   ngrok http http://127.0.0.1:5000
   ```
3. Copy the HTTPS URL (e.g., `https://abcd-1234.ngrok.io`). Use it in the extension popup as Backend URL.

## Chrome Extension
1. Go to `chrome://extensions` → enable Developer mode → Load unpacked → select `extension/` folder.
2. Click the extension icon → set Backend URL to your ngrok URL → add comma-separated keywords → Save.
3. Open `https://x.com` (or `https://twitter.com`). Tweets flagged by AI or keywords are masked with a Show button.

## Notes
- Model used: `unitary/unbiased-toxic-roberta` via `transformers` pipeline.
- For teammates: everyone can use the same ngrok URL to hit your local backend during demos.
