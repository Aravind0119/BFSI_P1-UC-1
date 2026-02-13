import os
import json
import pandas as pd
import base64
import xml.etree.ElementTree as ET
from flask import Flask, request, jsonify

app = Flask(__name__)

# Store only ONE file data in memory
stored_data = None


# -----------------------------
# XML to Dict Converter
# -----------------------------
def xml_to_dict(element):
    return {
        element.tag: {
            "text": element.text,
            "attributes": element.attrib,
            "children": [xml_to_dict(child) for child in element]
        }
    }


# -----------------------------
# Upload Page
# -----------------------------
@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    global stored_data

    # Show Upload Form
    if request.method == "GET":
        return """
        <h2>Upload Any File</h2>
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file" required>
            <button type="submit">Upload</button>
        </form>
        """

    # Handle Upload
    if "file" not in request.files:
        return "No file selected"

    file = request.files["file"]
    filename = file.filename.lower()

    try:
        # CSV
        if filename.endswith(".csv"):
            df = pd.read_csv(file)
            stored_data = df.to_dict(orient="records")

        # JSON
        elif filename.endswith(".json"):
            stored_data = json.load(file)

        # Excel
        elif filename.endswith(".xlsx"):
            df = pd.read_excel(file)
            stored_data = df.to_dict(orient="records")

        # TXT
        elif filename.endswith(".txt"):
            content = file.read().decode("utf-8")
            stored_data = {"text_content": content}

        # XML
        elif filename.endswith(".xml"):
            tree = ET.parse(file)
            root = tree.getroot()
            stored_data = xml_to_dict(root)

        # Other files (pdf, image, etc.)
        else:
            binary_data = file.read()
            encoded = base64.b64encode(binary_data).decode("utf-8")
            stored_data = {
                "filename": filename,
                "base64_data": encoded
            }

        return """
        <h3>File Uploaded & Converted to JSON Successfully</h3>
        <a href="/webhook">View Stored JSON</a>
        """

    except Exception as e:
        return f"Error processing file: {str(e)}"


# -----------------------------
# Webhook Endpoint
# -----------------------------
@app.route("/webhook", methods=["GET"])
def webhook():
    global stored_data

    if stored_data is None:
        return jsonify({"message": "No data stored yet"})

    return jsonify({
        "status": "Success",
        "data": stored_data
    })


# -----------------------------
# Home Page (Optional)
# -----------------------------
@app.route("/")
def home():
    return """
    <h2>Webhook Dashboard</h2>
    <a href="/upload">Upload File</a><br><br>
    <a href="/webhook">View Stored Data</a>
    """


# -----------------------------
# Run for Render
# -----------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
