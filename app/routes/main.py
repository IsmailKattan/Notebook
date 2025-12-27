from flask import Blueprint, render_template, redirect, request
from flask_login import login_required, current_user
from app.services.note_service import NoteService
from app.services.category_service import CategoryService

bp = Blueprint('main', __name__)

@bp.route('/', methods=['POST', 'GET'] , endpoint='index')
@login_required
def index():

    categories = CategoryService.get_all_categories(current_user.id)

    if request.method == "POST": 
        success, error = NoteService.create_note(
            request.form['title'],
            request.form['content'],
            request.form['tags'],
            request.form['color'],
            current_user.id,
            request.form.get('category', 'None'),
        )

        if success: 
            return redirect('/')
        else: 
            return f'ADD DATA ERROR: {error}'
        
    else: 
        notes = NoteService.get_user_notes(current_user.id)
        return render_template('index.html', notes=notes, categories=categories)
    