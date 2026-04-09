"""Authentication routes - login, register, logout for all roles."""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import User, SellerProfile
from extensions import db

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please fill in all fields.', 'danger')
            return render_template('login.html')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return _redirect_by_role(user)
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('products.product_list'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()

        # Validation
        errors = []
        if not username or not email or not password:
            errors.append('All fields are required.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered.')
        if User.query.filter_by(username=username).first():
            errors.append('Username already taken.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')

        user = User(
            username=username,
            email=email,
            role='customer',
            first_name=first_name,
            last_name=last_name
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/seller/register', methods=['GET', 'POST'])
def seller_register():
    if current_user.is_authenticated:
        return redirect(url_for('products.product_list'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        store_name = request.form.get('store_name', '').strip()
        store_description = request.form.get('store_description', '').strip()

        errors = []
        if not username or not email or not password or not store_name:
            errors.append('All required fields must be filled.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already registered.')
        if User.query.filter_by(username=username).first():
            errors.append('Username already taken.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('seller_register.html')

        user = User(username=username, email=email, role='seller')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        seller_profile = SellerProfile(
            user_id=user.id,
            store_name=store_name,
            description=store_description,
            contact_email=email
        )
        db.session.add(seller_profile)
        db.session.commit()

        flash('Seller account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('seller_register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


def _redirect_by_role(user):
    """Redirect user to appropriate dashboard based on role."""
    if user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif user.role == 'seller':
        return redirect(url_for('seller.dashboard'))
    return redirect(url_for('products.product_list'))
