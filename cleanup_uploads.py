import os
import shutil
from app import create_app, db
from app.models.analysis import Analysis
from datetime import datetime, timedelta

def cleanup_uploads(upload_dir='uploads', max_age_days=7):
    """
    Cleanup old uploaded files from the upload directory.
    
    Args:
        upload_dir (str): Path to the uploads directory
        max_age_days (int): Maximum age of files in days before deletion
    """
    if not os.path.exists(upload_dir):
        print(f"Upload directory {upload_dir} does not exist.")
        return

    # Calculate the cutoff date
    cutoff_date = datetime.now() - timedelta(days=max_age_days)
    
    # Track statistics
    total_files = 0
    deleted_files = 0
    total_size_freed = 0

    print(f"Starting cleanup of files older than {max_age_days} days...")

    # Walk through the upload directory
    for root, dirs, files in os.walk(upload_dir):
        for file in files:
            total_files += 1
            file_path = os.path.join(root, file)
            
            # Get file stats
            try:
                file_stat = os.stat(file_path)
                last_modified = datetime.fromtimestamp(file_stat.st_mtime)
                
                # Check if file is older than cutoff date
                if last_modified < cutoff_date:
                    file_size = os.path.getsize(file_path)
                    try:
                        os.remove(file_path)
                        total_size_freed += file_size
                        deleted_files += 1
                        print(f"Deleted: {file_path}")
                    except OSError as e:
                        print(f"Error deleting {file_path}: {e}")
            except OSError as e:
                print(f"Error accessing {file_path}: {e}")

    # Remove empty directories
    for root, dirs, files in os.walk(upload_dir, topdown=False):
        for dir_name in dirs:
            dir_path = os.path.join(root, dir_name)
            try:
                if not os.listdir(dir_path):  # Check if directory is empty
                    os.rmdir(dir_path)
                    print(f"Removed empty directory: {dir_path}")
            except OSError as e:
                print(f"Error removing directory {dir_path}: {e}")

    # Print summary
    print("\nCleanup Summary:")
    print(f"Total files scanned: {total_files}")
    print(f"Files deleted: {deleted_files}")
    print(f"Total space freed: {total_size_freed / (1024*1024):.2f} MB")

def cleanup_uploads_db():
    """Clean up uploaded files and database records."""
    app = create_app()
    
    with app.app_context():
        try:
            # Delete all analysis records from database
            Analysis.query.delete()
            db.session.commit()
            print("Deleted all analysis records from database")
            
            # Clean up uploads directory
            uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
            if os.path.exists(uploads_dir):
                shutil.rmtree(uploads_dir)
                os.makedirs(uploads_dir)
                print("Cleaned up uploads directory")
            
            print("Cleanup completed successfully")
        except Exception as e:
            print(f"Error during cleanup: {str(e)}")
            db.session.rollback()

if __name__ == "__main__":
    # You can modify these parameters as needed
    UPLOAD_DIR = "uploads"  # Change this to match your upload directory
    MAX_AGE_DAYS = 30       # Change this to set maximum file age
    
    cleanup_uploads(UPLOAD_DIR, MAX_AGE_DAYS)
    cleanup_uploads_db() 