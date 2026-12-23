import os
from flask import Flask, jsonify, render_template, request
from cin import check_batch, check_cin

app = Flask(__name__)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/check")
def api_check():
    data = request.get_json(silent=True) or {}
    cin = data.get("cin", request.form.get("cin", ""))
    if not str(cin).strip():
        return jsonify(error="Enter a CIN first."), 400
    return jsonify(check_cin(str(cin)))

@app.post("/api/batch")
def api_batch():
    data = request.get_json(silent=True) or {}
    text = data.get("text", request.form.get("text", ""))
    if not str(text).strip():
        return jsonify(error="Paste at least one CIN."), 400
    return jsonify(check_batch(str(text)))

@app.get("/healthz")
def healthz():
    return jsonify(status="ok")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
