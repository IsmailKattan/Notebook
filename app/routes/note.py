from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user
from app.services.note_service import NoteService 
from app.services.category_service import CategoryService
from app.services.opensearch_service import opensearch_service

bp = Blueprint('notes', __name__)

@bp.route("/delete/<int:id>", endpoint='delete')
@login_required
def delete(id: int): 
    note = NoteService.get_note_by_id(id)
    note_status = note.is_deleted
    if note.user_id != current_user.id:
        abort(403)

    success, error = NoteService.delete_note(id)

    if success: 
        if note_status: 
            return redirect('/trash')
        else:
            return redirect('/')
    else: 
        return f'DELETE DATA ERROR: {error}'
    
@bp.route('/edit/<int:id>', methods=["GET", "POST"], endpoint='edit')
@login_required
def edit(id: int): 
    note = NoteService.get_note_by_id(id)

    if note.user_id != current_user.id:
        abort(403)

    categories = CategoryService.get_all_categories(current_user.id)

    print(f'title: {note.title}')
    print(f'content: {note.content}')

    if request.method == 'POST':
        success, error= NoteService.update_note(
            note_id=id,
            title=request.form['title'],
            content=request.form['content'],
            tags=request.form['tags'],
            color=request.form['color'],
            category_name=request.form.get('category', 'None')

        ) 
        

        if success: 
            if note.is_deleted: 
                return redirect('/trash')
            else:
                return redirect('/')
        else: 
            return f'EDIT DATA ERROR: {error}'

    else:
        return render_template('index.html', note=note, categories=categories)
    

@bp.route('/category/<int:category_id>', endpoint= 'view_category')
@login_required
def view_category(category_id: int): 
    category = CategoryService.get_category_by_id(category_id=category_id)
    notes = NoteService.get_user_notes_by_category_id(category_id=category_id,user_id=current_user.id)
    categories = CategoryService.get_all_categories(current_user.id)

    return render_template('index.html', 
                           notes = notes, 
                           categories=categories,
                           active_category=category)

@bp.route('/category/delete/<int:category_id>', endpoint= 'delete_category')
@login_required
def delete_category(category_id: int): 
    notes = NoteService.get_user_notes(user_id=current_user.id)
    success, error = CategoryService.delete_category(category_id=category_id)
    categories = CategoryService.get_all_categories(current_user.id)
    

    if success: 
        return render_template('index.html', 
                                notes = notes, 
                           categories=categories)
    else: 
        return error

    


@bp.route('/trash', endpoint= 'view_deleted')
@login_required
def view_deleted(): 
    notes = NoteService.get_user_deleted_notes(current_user.id)
    categories = CategoryService.get_all_categories(current_user.id)
    for note in notes:
        note.color='#FF7F7F'
    return render_template('index.html', notes=notes, categories=categories)

@bp.route('/favorites', endpoint= 'view_favorites')
@login_required
def view_deleted(): 
    notes = NoteService.get_user_favorite_notes(current_user.id)
    categories = CategoryService.get_all_categories(current_user.id)
    return render_template('index.html', notes=notes, categories=categories)

@bp.route('/favorite/toggle/<int:note_id>', endpoint='toggle_favorite')
@login_required
def toggle_favorite(note_id):
    notes = NoteService.get_user_notes(current_user.id)
    categories = CategoryService.get_all_categories(current_user.id)
    NoteService.toggle_favorite(note_id=note_id)
     
    return render_template('index.html', notes=notes, categories=categories)

@bp.route('/search/hybrid', methods=['GET'], endpoint='search')
@login_required
def hybrid_search():
    query = request.args.get('q', '').strip()

    notes = []
    if query:
        notes = NoteService.hybrid_semantic_highlighted_search(
            query, current_user.id, 10
        )

    categories = CategoryService.get_all_categories(current_user.id)
    return render_template(
        'result_panel.html',
        notes=notes,
        categories=categories,
        query=query
    )
