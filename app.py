import os
from flask import Flask, request, jsonify, send_from_directory
from operations import upload_file, get_files, remove_file, UPLOAD_FOLDER
app = Flask(__name__) 

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "kivora-development-key")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

def get_active_user_id():
    return (
        request.args.get("user_id")
        or request.form.get("user_id")
        or (request.get_json(silent=True) or {}).get("user_id")
        or 1
    )
@app.route("/")
def home():
    return "KIVORA File Upload System is Running!"

@app.route("/upload", methods=["POST"])
def upload():
    user_id = get_active_user_id()

    if "file" not in request.files:
        return jsonify({"message": "No file selected"}), 400

    file = request.files["file"]

    success, message = upload_file(file, user_id)

    if success:
        return jsonify({"message": message}), 200

    return jsonify({"message": message}), 400

@app.route("/files", methods=["GET"])
def files():
    user_id = get_active_user_id()

    user_files = get_files(user_id)
    result = []

    for item in user_files:
        # التعامل الآمن لاستخراج البيانات سواء كانت Row/Dict أو Tuple
        try:
            file_id = item["id"]
            name = item["original_name"]
            file_type = item["file_type"]
        except (TypeError, KeyError, IndexError):
            file_id = item[0]
            name = item[2]
            file_type = item[4]

        result.append({
            "id": file_id,
            "name": name,
            "type": file_type
        })

    return jsonify(result)

@app.route("/download/<int:file_id>", methods=["GET"])
def download(file_id):
    user_id = get_active_user_id()

    user_files = get_files(user_id)

    for item in user_files:
        try:
            current_id = item["id"]
            stored_name = item["stored_name"]
            original_name = item["original_name"]
        except (TypeError, KeyError, IndexError):
            current_id = item[0]
            stored_name = item[3]
            original_name = item[2]

        if current_id == file_id:
            return send_from_directory(
                UPLOAD_FOLDER,
                stored_name,
                as_attachment=True,
                download_name=original_name
            )

    return jsonify({"message": "File not found"}), 404

@app.route("/delete/<int:file_id>", methods=["DELETE"])
def delete(file_id):
    user_id = get_active_user_id()

    if remove_file(file_id, user_id):
        return jsonify({"message": "File deleted successfully"})

    return jsonify({"message": "File not found"}), 404

if __name__ == "__main__":
    app.run(debug=True) 