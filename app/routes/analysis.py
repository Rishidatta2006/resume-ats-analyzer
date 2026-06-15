from flask import Blueprint, render_template, request, jsonify, current_app, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app.models.analysis import Analysis
from app import db
from app.utils.text_extractor import TextExtractor
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import FileField, TextAreaField
from wtforms.validators import DataRequired

bp = Blueprint('analysis', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class UploadForm(FlaskForm):
    resume = FileField('Resume', validators=[DataRequired()])
    job_description = TextAreaField('Job Description')

@bp.route('/analyze', methods=['GET', 'POST'])
@login_required
def analyze():
    form = UploadForm()
    if form.validate_on_submit():
        try:
            # Get the uploaded file
            file = form.resume.data
            job_description = form.job_description.data
            
            if not file or not allowed_file(file.filename):
                flash('Invalid file type. Please upload a PDF or DOCX file.', 'error')
                return redirect(request.url)
            
            # Secure the filename and save the file
            filename = secure_filename(file.filename)
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(file_path)
            
            # Extract text from the resume
            text_extractor = TextExtractor()
            resume_text = text_extractor.extract_text(file_path)
            
            # Analyze the resume
            ats_score, feedback = Analysis.calculate_ats_score(resume_text, job_description)
            
            # Create analysis record
            analysis = Analysis(
                user_id=current_user.id,
                filename=filename,
                file_path=file_path,
                job_description=job_description,
                ats_score=ats_score,
                format_issues=feedback.get('format_issues', []),
                section_issues=feedback.get('section_issues', []),
                language_issues=feedback.get('language_issues', []),
                missing_keywords=feedback.get('missing_keywords', []),
                recommendations=feedback.get('recommendations', [
                    "Improve formatting and structure",
                    "Add missing keywords from job description",
                    "Fix language and grammar issues",
                    "Include all important sections"
                ]),
                status='completed',
                completed_at=datetime.utcnow()
            )
            
            db.session.add(analysis)
            db.session.commit()
            
            return redirect(url_for('analysis.view', analysis_id=analysis.id))
            
        except Exception as e:
            current_app.logger.error(f"Error analyzing resume: {str(e)}")
            flash('An error occurred while analyzing the resume. Please try again.', 'error')
            if os.path.exists(file_path):
                os.remove(file_path)
            return redirect(request.url)
    
    return render_template('analysis/upload.html', form=form)

@bp.route('/analysis/<int:analysis_id>')
@login_required
def view(analysis_id):
    analysis = Analysis.query.get_or_404(analysis_id)
    if analysis.user_id != current_user.id:
        flash('You do not have permission to view this analysis.', 'error')
        return redirect(url_for('dashboard.index'))
    
    return render_template('analysis/view.html', analysis=analysis)

@bp.route('/analysis/<int:id>/delete', methods=['POST'])
@login_required
def delete_analysis(id):
    analysis = Analysis.query.get_or_404(id)
    if analysis.user_id != current_user.id:
        flash('You do not have permission to delete this analysis.', 'error')
        return redirect(url_for('dashboard.index'))
    
    # Delete file
    try:
        if os.path.exists(analysis.file_path):
            os.remove(analysis.file_path)
    except Exception as e:
        current_app.logger.error(f"Error deleting file: {str(e)}")
    
    db.session.delete(analysis)
    db.session.commit()
    flash('Analysis deleted successfully.', 'success')
    return redirect(url_for('dashboard.index')) 