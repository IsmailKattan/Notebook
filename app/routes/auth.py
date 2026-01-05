from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.services.auth_service import AuthService
from flask_restx import Api, Resource, fields

bp = Blueprint('auth', __name__)


@bp.route('/register', methods=['GET', 'POST'])
def register(): 
    if current_user.is_authenticated: 
        return redirect(url_for('main.index'))
    
    if request.method == 'POST': 
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password: 
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        success, result = AuthService.register_user(username, email, password)

        if success: 
            flash('Registration successful! You can now log in', 'success')
            return redirect(url_for('auth.login'))
        else: 
            flash(result, 'error')
    
    return render_template('register.html', 
                                 show_header=False, 
                                 show_sidebar=False, 
                                 show_footer=False, 
                                 is_login=True)

@bp.route('/login', methods=['GET','POST'], endpoint='login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST': 
        username = request.form['username']
        password = request.form['password']
        remember = request.form.get('remember', False)

        success, result = AuthService.login_user(username, password)

        if success: 
            login_user(result, remember=remember)
            flash('Login successful!', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('main.index'))
        
        else: 
            flash(result, 'error')

        return render_template('login.html', 
                                 show_header=False, 
                                 show_sidebar=False, 
                                 show_footer=False, 
                                 is_login=True)
    
    return render_template('login.html', 
                                 show_header=False, 
                                 show_sidebar=False, 
                                 show_footer=False, 
                                 is_login=True)
    

@bp.route('/logout')
@login_required
def logout(): 
    logout_user()
    flash('Logout successful!', 'success')
    return redirect(url_for('auth.login'))
