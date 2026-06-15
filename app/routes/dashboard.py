from flask import Blueprint, render_template, jsonify, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.analysis import Analysis
from app import db
from datetime import datetime, timedelta
import json

bp = Blueprint('dashboard', __name__)

@bp.route('/')
@login_required
def index():
    # Get recent analyses
    recent_analyses = Analysis.query.filter_by(user_id=current_user.id)\
        .order_by(Analysis.created_at.desc())\
        .limit(10)\
        .all()
    
    # Calculate stats
    total_analyses = Analysis.query.filter_by(user_id=current_user.id).count()
    completed_analyses = Analysis.query.filter_by(user_id=current_user.id, status='completed').count()
    failed_analyses = Analysis.query.filter_by(user_id=current_user.id, status='failed').count()
    
    # Calculate average ATS score
    avg_score_result = db.session.query(db.func.avg(Analysis.ats_score))\
        .filter(Analysis.user_id == current_user.id, Analysis.status == 'completed')\
        .scalar()
    avg_ats_score = float(avg_score_result) if avg_score_result is not None else 0.0
    
    # Prepare chart data for the last 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Get analyses within the date range
    analyses = Analysis.query.filter(
        Analysis.user_id == current_user.id,
        Analysis.status == 'completed',
        Analysis.created_at >= start_date,
        Analysis.created_at <= end_date
    ).all()
    
    # Create date range and initialize scores
    date_range = []
    scores = []
    current_date = start_date
    
    # Group analyses by date
    analyses_by_date = {}
    for analysis in analyses:
        date_str = analysis.created_at.strftime('%Y-%m-%d')
        if date_str not in analyses_by_date:
            analyses_by_date[date_str] = []
        analyses_by_date[date_str].append(analysis.ats_score)
    
    # Fill in the data
    while current_date <= end_date:
        date_str = current_date.strftime('%Y-%m-%d')
        date_range.append(date_str)
        
        if date_str in analyses_by_date:
            # Calculate average score for this date
            daily_scores = analyses_by_date[date_str]
            avg_score = sum(daily_scores) / len(daily_scores)
            scores.append(float(avg_score))
        else:
            scores.append(0.0)
            
        current_date += timedelta(days=1)
    
    # Prepare chart data
    chart_data = {
        'labels': date_range,
        'values': scores
    }
    
    return render_template('dashboard/index.html',
                         recent_analyses=recent_analyses,
                         stats={
                             'total_analyses': total_analyses,
                             'completed_analyses': completed_analyses,
                             'failed_analyses': failed_analyses,
                             'avg_ats_score': avg_ats_score
                         },
                         chart_data=chart_data)

@bp.route('/analytics')
@login_required
def analytics():
    """Return metrics for all completed analyses"""
    try:
        # Get all completed analyses for the user
        analyses = Analysis.query.filter_by(
            user_id=current_user.id,
            status='completed'
        ).order_by(Analysis.created_at.desc()).all()
        
        if not analyses:
            return jsonify({
                'error': 'No completed analyses found'
            }), 404
            
        # Calculate metrics
        total_analyses = len(analyses)
        avg_ats_score = sum(a.ats_score for a in analyses) / total_analyses if total_analyses > 0 else 0
        
        # Get date range from query parameters
        days = request.args.get('days', default=30, type=int)
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Filter analyses within the date range
        filtered_analyses = [a for a in analyses if start_date <= a.created_at <= end_date]
        
        # Group analyses by date
        date_groups = {}
        for analysis in filtered_analyses:
            date_str = analysis.created_at.strftime('%Y-%m-%d')
            if date_str not in date_groups:
                date_groups[date_str] = []
            date_groups[date_str].append(analysis)
        
        # Calculate daily averages
        dates = []
        scores = []
        for date in sorted(date_groups.keys()):
            daily_analyses = date_groups[date]
            avg_score = sum(a.ats_score for a in daily_analyses) / len(daily_analyses)
            dates.append(date)
            scores.append(round(avg_score, 2))
        
        # Ensure we have data points for all dates in the range
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            if date_str not in date_groups:
                dates.append(date_str)
                scores.append(0.0)
            current_date += timedelta(days=1)
        
        # Sort dates and scores together
        sorted_data = sorted(zip(dates, scores))
        dates, scores = zip(*sorted_data) if sorted_data else ([], [])
        
        return jsonify({
            'total_analyses': total_analyses,
            'avg_ats_score': round(avg_ats_score, 2),
            'chart_data': {
                'labels': dates,
                'values': scores
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Error in analytics: {str(e)}")
        return jsonify({
            'error': 'Failed to fetch analytics data'
        }), 500

@bp.route('/settings')
@login_required
def settings():
    return render_template('dashboard/settings.html')

@bp.route('/upgrade')
@login_required
def upgrade():
    return render_template('dashboard/upgrade.html') 