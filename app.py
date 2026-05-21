from flask import Flask, render_template, request, jsonify, send_file
import json, io
from compliance_engine import classify_risk, generate_checklist, generate_pdf_report
import os

app = Flask(__name__)

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/app")
def application():
    return render_template("app.html")

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    risk_level = classify_risk(data)
    checklist   = generate_checklist(risk_level, data)
    return jsonify({"risk_level": risk_level, "checklist": checklist, "project_name": data.get("project_name","Mon IA")})

@app.route("/api/report", methods=["POST"])
def report():
    data = request.get_json()
    risk_level = classify_risk(data)
    pdf_bytes  = generate_pdf_report(data, risk_level)
    buf = io.BytesIO(pdf_bytes)
    buf.seek(0)
    return send_file(buf, mimetype="application/pdf",
                     as_attachment=True, download_name="rapport_conformite_aiact.pdf")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5002))
    app.run(host="0.0.0.0", port=port, debug=False)