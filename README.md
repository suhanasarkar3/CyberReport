# CyberReport — deployable AI-assisted VAPT report generator

## Deploy online with Render

1. Create a private GitHub repository.
2. Extract this ZIP and push the contents of this project folder to the repository.
3. Sign in at https://render.com and connect your GitHub account.
4. Choose **New → Blueprint**, then select the repository. Render detects `render.yaml`.
5. Create the service. In Render's Environment settings, set `OPENAI_API_KEY` to your own OpenAI API key. Keep it secret; never commit it to GitHub or place it in browser code.
6. Deploy. Render will provide a public HTTPS URL when deployment succeeds.

## Local development

Python 3.10+ is required.

Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:OPENAI_API_KEY="your-api-key"
python app.py
```

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-api-key"
python app.py
```

Open http://127.0.0.1:5000.

## Features
- Add multiple vulnerability findings.
- Generate AI-assisted descriptions, impacts and recommendations.
- Edit each field independently.
- Regenerate AI content.
- Set optional severity.
- Export a PDF report.

## Production considerations
This is a starter implementation, not a fully hardened multi-user production service. Before using it with real client data, add authentication and authorization, CSRF protection, rate limiting, secure logging, retention controls, and a privacy review. Do not submit confidential client details unless your organization has approved the hosting and AI data-processing arrangement. Validate all generated statements against assessment evidence.

OpenAI API usage requires an API key and may incur separate charges. A ChatGPT subscription does not automatically include API credits.
