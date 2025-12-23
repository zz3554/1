from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app import db
from app.views import bp
from app.forms import SupplierForm
from app.models import Supplier

@bp.route('/suppliers')
@login_required
def supplier_list():
    suppliers = Supplier.query.order_by(Supplier.supplier_code).all()
    return render_template('supplier/list.html', suppliers=suppliers)

@bp.route('/suppliers/create', methods=['GET', 'POST'])
@login_required
def create_supplier():
    form = SupplierForm()
    
    if form.validate_on_submit():
        try:
            # 创建供应商
            supplier = Supplier(
                supplier_code=form.supplier_code.data,
                name=form.name.data,
                contact_person=form.contact_person.data,
                phone=form.phone.data,
                email=form.email.data,
                address=form.address.data,
                tax_id=form.tax_id.data,
                bank_account=form.bank_account.data,
                bank_name=form.bank_name.data,
                status=form.status.data
            )
            db.session.add(supplier)
            db.session.commit()
            flash('供应商创建成功！', 'success')
            return redirect(url_for('views.supplier_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'供应商创建失败：{str(e)}', 'danger')
    
    return render_template('supplier/create.html', form=form)

@bp.route('/suppliers/edit/<int:supplier_id>', methods=['GET', 'POST'])
@login_required
def edit_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    
    # 初始化表单数据
    form = SupplierForm(obj=supplier)
    
    if form.validate_on_submit():
        try:
            # 更新供应商信息
            supplier.supplier_code = form.supplier_code.data
            supplier.name = form.name.data
            supplier.contact_person = form.contact_person.data
            supplier.phone = form.phone.data
            supplier.email = form.email.data
            supplier.address = form.address.data
            supplier.tax_id = form.tax_id.data
            supplier.bank_account = form.bank_account.data
            supplier.bank_name = form.bank_name.data
            supplier.status = form.status.data
            
            db.session.commit()
            flash('供应商更新成功！', 'success')
            return redirect(url_for('views.supplier_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'供应商更新失败：{str(e)}', 'danger')
    
    return render_template('supplier/edit.html', form=form, supplier=supplier)

@bp.route('/suppliers/delete/<int:supplier_id>', methods=['POST'])
@login_required
def delete_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    
    try:
        db.session.delete(supplier)
        db.session.commit()
        flash('供应商删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'供应商删除失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.supplier_list'))

@bp.route('/suppliers/<int:supplier_id>')
@login_required
def supplier_detail(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    return render_template('supplier/detail.html', supplier=supplier)
