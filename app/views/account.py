from flask import render_template, redirect, url_for, flash
from app import db
from app.views import bp
from app.forms import AccountForm
from app.models import Account
from datetime import datetime

@bp.route('/accounts')
def account_list():
    accounts = Account.query.order_by(Account.code).all()
    return render_template('account/list.html', accounts=accounts)

@bp.route('/accounts/create', methods=['GET', 'POST'])
def create_account():
    form = AccountForm()
    
    # 设置父科目选项
    form.parent_id.choices = [(0, '无上级科目')] + [(account.id, f'{account.code} - {account.name}') for account in Account.query.order_by(Account.code).all()]
    
    if form.validate_on_submit():
        try:
            # 处理父科目
            parent_id = form.parent_id.data if form.parent_id.data != 0 else None
            
            # 创建科目
            account = Account(
                code=form.code.data,
                name=form.name.data,
                category=form.category.data,
                type=form.type.data,
                parent_id=parent_id,
                balance_direction=form.balance_direction.data,
                status=form.status.data
            )
            
            db.session.add(account)
            db.session.commit()
            flash('科目创建成功！', 'success')
            return redirect(url_for('views.account_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'科目创建失败：{str(e)}', 'danger')
    
    return render_template('account/create.html', form=form)

@bp.route('/accounts/edit/<int:account_id>', methods=['GET', 'POST'])
def edit_account(account_id):
    account = Account.query.get_or_404(account_id)
    form = AccountForm(obj=account)
    
    # 设置父科目选项（排除自身）
    form.parent_id.choices = [(0, '无上级科目')] + [(a.id, f'{a.code} - {a.name}') for a in Account.query.filter(Account.id != account_id).order_by(Account.code).all()]
    
    # 设置当前父科目值
    form.parent_id.data = account.parent_id or 0
    
    if form.validate_on_submit():
        try:
            # 处理父科目
            parent_id = form.parent_id.data if form.parent_id.data != 0 else None
            
            # 更新科目信息
            account.code = form.code.data
            account.name = form.name.data
            account.category = form.category.data
            account.type = form.type.data
            account.parent_id = parent_id
            account.balance_direction = form.balance_direction.data
            account.status = form.status.data
            account.updated_at = datetime.utcnow()
            
            db.session.commit()
            flash('科目更新成功！', 'success')
            return redirect(url_for('views.account_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'科目更新失败：{str(e)}', 'danger')
    
    return render_template('account/edit.html', form=form, account=account)

@bp.route('/accounts/delete/<int:account_id>', methods=['POST'])
def delete_account(account_id):
    account = Account.query.get_or_404(account_id)
    
    # 检查是否有子科目
    if account.children:
        flash('该科目存在子科目，无法删除！', 'warning')
        return redirect(url_for('views.account_list'))
    
    # 检查是否有凭证明细使用该科目
    if account.voucher_details.count() > 0:
        flash('该科目已被凭证使用，无法删除！', 'warning')
        return redirect(url_for('views.account_list'))
    
    try:
        db.session.delete(account)
        db.session.commit()
        flash('科目删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'科目删除失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.account_list'))

@bp.route('/accounts/<int:account_id>')
def account_detail(account_id):
    account = Account.query.get_or_404(account_id)
    return render_template('account/detail.html', account=account)