from flask import render_template, redirect, url_for, flash, request
from app import db
from app.views import bp
from app.forms import TaxDeclarationForm
from app.models import TaxDeclaration
from datetime import datetime

@bp.route('/tax_declarations')
def tax_declaration_list():
    tax_declarations = TaxDeclaration.query.order_by(TaxDeclaration.declaration_date.desc(), TaxDeclaration.declaration_code.desc()).all()
    return render_template('tax/list.html', tax_declarations=tax_declarations)

@bp.route('/tax_declarations/create', methods=['GET', 'POST'])
def create_tax_declaration():
    form = TaxDeclarationForm()
    
    if form.validate_on_submit():
        try:
            # 自动生成申报单号
            declaration_code = TaxDeclaration.generate_declaration_code(
                form.tax_type.data, 
                form.period.data
            )
            
            # 创建税务申报
            tax_declaration = TaxDeclaration(
                declaration_code=declaration_code,
                period=form.period.data,
                declaration_date=form.declaration_date.data,
                tax_type=form.tax_type.data,
                status=form.status.data,
                total_amount=form.total_amount.data,
                paid_amount=form.paid_amount.data,
                payment_date=form.payment_date.data,
                notes=form.notes.data,
                created_by=form.created_by.data
            )
            
            db.session.add(tax_declaration)
            db.session.commit()
            flash('税务申报创建成功！', 'success')
            return redirect(url_for('views.tax_declaration_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'税务申报创建失败：{str(e)}', 'danger')
    
    return render_template('tax/create.html', form=form)

@bp.route('/tax_declarations/edit/<int:declaration_id>', methods=['GET', 'POST'])
def edit_tax_declaration(declaration_id):
    tax_declaration = TaxDeclaration.query.get_or_404(declaration_id)
    
    # 初始化表单数据
    form = TaxDeclarationForm(obj=tax_declaration)
    
    if form.validate_on_submit():
        try:
            # 更新税务申报信息
            tax_declaration.period = form.period.data
            tax_declaration.declaration_date = form.declaration_date.data
            tax_declaration.tax_type = form.tax_type.data
            tax_declaration.status = form.status.data
            tax_declaration.total_amount = form.total_amount.data
            tax_declaration.paid_amount = form.paid_amount.data
            tax_declaration.payment_date = form.payment_date.data
            tax_declaration.notes = form.notes.data
            
            db.session.commit()
            flash('税务申报更新成功！', 'success')
            return redirect(url_for('views.tax_declaration_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'税务申报更新失败：{str(e)}', 'danger')
    
    return render_template('tax/edit.html', form=form, tax_declaration=tax_declaration)

@bp.route('/tax_declarations/delete/<int:declaration_id>', methods=['POST'])
def delete_tax_declaration(declaration_id):
    tax_declaration = TaxDeclaration.query.get_or_404(declaration_id)
    
    if tax_declaration.status != 'draft':
        flash('只有草稿状态的税务申报才能删除！', 'warning')
        return redirect(url_for('views.tax_declaration_list'))
    
    try:
        db.session.delete(tax_declaration)
        db.session.commit()
        flash('税务申报删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'税务申报删除失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.tax_declaration_list'))

@bp.route('/tax_declarations/<int:declaration_id>')
def tax_declaration_detail(declaration_id):
    tax_declaration = TaxDeclaration.query.get_or_404(declaration_id)
    return render_template('tax/detail.html', tax_declaration=tax_declaration)

@bp.route('/tax_declarations/approve/<int:declaration_id>', methods=['POST'])
def approve_tax_declaration(declaration_id):
    tax_declaration = TaxDeclaration.query.get_or_404(declaration_id)
    
    if tax_declaration.status != 'submitted':
        flash('只有已提交状态的税务申报才能审批！', 'warning')
        return redirect(url_for('views.tax_declaration_list'))
    
    try:
        tax_declaration.status = 'approved'
        db.session.commit()
        flash('税务申报审批成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'税务申报审批失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.tax_declaration_list'))

@bp.route('/tax_declarations/mark_paid/<int:declaration_id>', methods=['POST'])
def mark_tax_declaration_paid(declaration_id):
    tax_declaration = TaxDeclaration.query.get_or_404(declaration_id)
    
    if tax_declaration.status not in ['submitted', 'approved']:
        flash('只有已提交或已审批状态的税务申报才能标记为已缴纳！', 'warning')
        return redirect(url_for('views.tax_declaration_list'))
    
    try:
        tax_declaration.status = 'paid'
        tax_declaration.paid_amount = tax_declaration.total_amount
        tax_declaration.payment_date = datetime.now().date()
        db.session.commit()
        flash('税务申报标记为已缴纳成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'税务申报标记为已缴纳失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.tax_declaration_list'))
