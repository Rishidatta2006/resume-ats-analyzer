import os
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

def allowed_file(filename):
    """Check if the file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, upload_folder):
    """Save a file to the upload folder and return the filename."""
    filename = secure_filename(file.filename)
    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)
    return filename

def get_file_path(filename, upload_folder):
    """Get the full path of a file in the upload folder."""
    return os.path.join(upload_folder, filename)

def delete_file(filename, upload_folder):
    """Delete a file from the upload folder."""
    file_path = get_file_path(filename, upload_folder)
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False 