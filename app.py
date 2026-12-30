import os, json, io
from flask import Flask, render_template, request, jsonify, send_file
from openai import OpenAI
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from xml.sax.saxutils import escape

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

def ai_client():
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to your environment and restart the app.")
    return OpenAI(api_key=key)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/generate")
def generate():
    data = request.get_json(force=True)
    name = (data.get("vulnerability") or "").strip()
    context = (data.get("context") or "").strip()
    if not name:
        return jsonify(error="Enter a vulnerability name."), 400
    prompt = f"""You are assisting an authorized cybersecurity assessor in writing a VAPT report.
Create concise, technically accurate report text for the vulnerability named: {name}
Assessment context supplied by the user: {context or "Not provided"}.
Return ONLY valid JSON with exactly these keys:
"description": one or two sentences describing the issue without claiming unverified facts;
"impact": practical potential business/technical impact, conditional where exploitability depends on configuration;
"recommendations": specific, actionable remediation steps.
Do not invent evidence, affected assets, exploit results, CVEs, or compliance violations.
Keep each field suitable for a professional penetration-testing report."""
    try:
        client = ai_client()
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt
        )
        raw = response.output_text.strip()
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.startswith("json"):
                raw = raw[4:].strip()
        result = json.loads(raw)
        for field in ("description", "impact", "recommendations"):
            if not isinstance(result.get(field), str) or not result[field].strip():
                raise ValueError("AI response did not contain all required fields.")
        return jsonify({k: result[k].strip() for k in ("description", "impact", "recommendations")})
    except Exception as e:
        return jsonify(error=str(e)), 500

@app.post("/api/report.pdf")
def report_pdf():
    data = request.get_json(force=True)
    items = data.get("items", [])
    title = (data.get("title") or "Vulnerability Assessment Report").strip()
    if not items:
        return jsonify(error="Add at least one vulnerability before exporting."), 400

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                            topMargin=18*mm, bottomMargin=18*mm, title=title)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], textColor=colors.HexColor("#14243a"), spaceAfter=12))
    styles.add(ParagraphStyle(name="VulnHeading", parent=styles["Heading2"], textColor=colors.HexColor("#175c83"), spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="FieldHeading", parent=styles["Heading4"], textColor=colors.HexColor("#26384a"), spaceBefore=6, spaceAfter=2))
    story = [Paragraph(escape(title), styles["ReportTitle"]),
             Paragraph("Prepared using CyberReport. Validate all generated content against assessment evidence before issuing.", styles["Italic"]),
             Spacer(1, 10)]
    for i, item in enumerate(items, 1):
        vuln = escape(str(item.get("vulnerability", "Unnamed vulnerability")))
        story.append(Paragraph(f"{i}. {vuln}", styles["VulnHeading"]))
        for label, key in (("Description", "description"), ("Impact", "impact"), ("Recommendations", "recommendations")):
            story.append(Paragraph(label, styles["FieldHeading"]))
            body = escape(str(item.get(key, "") or "Not provided")).replace("\n", "<br/>")
            story.append(Paragraph(body, styles["BodyText"]))
        severity = item.get("severity")
        if severity:
            story.append(Paragraph(f"<b>Severity:</b> {escape(str(severity))}", styles["BodyText"]))
        story.append(Spacer(1, 8))
    doc.build(story)
    buffer.seek(0)
    return send_file(buffer, mimetype="application/pdf", as_attachment=True, download_name="CyberReport.pdf")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
