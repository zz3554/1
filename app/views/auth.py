from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app.views import bp
from app.forms.user_forms import LoginForm, RegistrationForm
from app.models import User
from app import db

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('views.voucher_list'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.verify_password(form.password.data):
            flash('用户名或密码错误', 'danger')
            return redirect(url_for('views.login'))
        if not user.status:
            flash('账号已被禁用', 'danger')
            return redirect(url_for('views.login'))
        
        login_user(user, remember=form.remember.data)
        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('views.voucher_list'))
    
    return render_template('auth/login.html', title='登录', form=form)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('views.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            user = User(
                username=form.username.data,
                email=form.email.data,
                password=form.password.data
            )
            db.session.add(user)
            db.session.commit()
            flash('注册成功！请登录', 'success')
            return redirect(url_for('views.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败：{str(e)}', 'danger')
    
    return render_template('auth/register.html', title='注册', form=form)


@bp.route('/logout')
def logout():
    logout_user()
    flash('已成功退出登录', 'info')
    return redirect(url_for('views.login'))


@bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', title='个人资料')