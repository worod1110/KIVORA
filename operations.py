import os
import uuid
import mimetypes
from werkzeug.utils import secure_filename
from database import save_file_record, get_user_files, delete_file_record

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")

ALLOWED_EXTENSIONS = {
    "png", "jpg", "jpeg", "gif", "webp",
    "pdf", "doc", "docx", "txt",
    "xlsx", "pptx", "csv"
}

def upload_file(file, user_id):
    if not file or not file.filename:
        return False, "No file selected"

    original_name = secure_filename(file.filename)

    if not original_name or "." not in original_name:
        return False, "Invalid file name"

    extension = original_name.rsplit(".", 1)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "File type not allowed"

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    stored_name = uuid.uuid4().hex + "." + extension
    file_path = os.path.join(UPLOAD_FOLDER, stored_name)

    file_type = mimetypes.guess_type(original_name)[0]

    try:
        file.save(file_path)

        # تم تصحيح تمرير file_path بدلاً من stored_name المكررة
        save_file_record(
            user_id,
            original_name,
            stored_name,
            file_type,
            file_path
        )

        return True, "File uploaded successfully!"

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        return False, "Upload failed"

def get_files(user_id):
    return get_user_files(user_id)

def remove_file(file_id, user_id):
    files = get_user_files(user_id)

    for item in files:
        # التعامل بأمان سواء كانت البيانات تُرجع كـ dictionary/row أو tuple
        try:
            current_id = item["id"]
            stored_filename = item["stored_name"]
        except (TypeError, KeyError, IndexError):
            current_id = item[0]
            stored_filename = item[3]

        if current_id == file_id:
            stored_name = os.path.basename(stored_filename)
            file_path = os.path.join(UPLOAD_FOLDER, stored_name)

            if os.path.isfile(file_path):
                os.remove(file_path)

            return delete_file_record(file_id, user_id)

    return False 