from flask import render_template, redirect, url_for, flash, request
from app import db
from app.views import bp
from app.forms import PurchaseOrderForm
from app.models import PurchaseOrder, PurchaseOrderDetail
from datetime import datetime

@bp.route('/purchase_orders')
def purchase_order_list():
    purchase_orders = PurchaseOrder.query.order_by(PurchaseOrder.order_date.desc(), PurchaseOrder.po_number.desc()).all()
    return render_template('purchase/list.html', purchase_orders=purchase_orders)

@bp.route('/purchase_orders/create', methods=['GET', 'POST'])
def create_purchase_order():
    form = PurchaseOrderForm()
    
    if form.validate_on_submit():
        try:
            print(f"\n=== 保存采购订单开始 ===")
            print(f"订单号: {form.po_number.data}")
            print(f"订单日期: {form.order_date.data}")
            print(f"供应商ID: {form.supplier_id.data}")
            print(f"制单人: {form.created_by.data}")
            
            # 创建采购订单
            purchase_order = PurchaseOrder(
                po_number=form.po_number.data,
                order_date=form.order_date.data,
                supplier_id=form.supplier_id.data,
                total_amount=0,
                status='draft',
                created_by=form.created_by.data
            )
            db.session.add(purchase_order)
            db.session.flush()  # 获取purchase_order.id
            
            print(f"订单ID: {purchase_order.id}")
            
            # 创建采购订单明细
            total_amount = 0
            for i, detail_form in enumerate(form.details):
                if detail_form.product_name.data and detail_form.quantity.data > 0 and detail_form.unit_price.data > 0:
                    amount = detail_form.quantity.data * detail_form.unit_price.data
                    detail = PurchaseOrderDetail(
                        purchase_order_id=purchase_order.id,
                        product_name=detail_form.product_name.data,
                        quantity=detail_form.quantity.data,
                        unit_price=detail_form.unit_price.data,
                        amount=amount,
                        account_id=detail_form.account_id.data if detail_form.account_id.data != 0 else None
                    )
                    total_amount += amount
                    db.session.add(detail)
                    print(f"明细{i+1}: {detail_form.product_name.data}, 数量: {detail_form.quantity.data}, 金额: {amount}")
            
            # 更新订单总金额
            purchase_order.total_amount = total_amount
            print(f"总金额: {total_amount}")
            
            db.session.commit()
            print("=== 保存采购订单成功 ===")
            
            flash('采购订单创建成功！', 'success')
            return redirect(url_for('views.purchase_order_detail', po_id=purchase_order.id))  # 直接跳转到
        except Exception as e:
            db.session.rollback()
            flash(f'采购订单创建失败：{str(e)}', 'danger')
    
    return render_template('purchase/create.html', form=form)

@bp.route('/purchase_orders/edit/<int:po_id>', methods=['GET', 'POST'])
def edit_purchase_order(po_id):
    purchase_order = PurchaseOrder.query.get_or_404(po_id)
    
    # 初始化表单数据
    form = PurchaseOrderForm(obj=purchase_order)
    
    # 清除默认的明细字段列表，添加现有明细
    form.details = form.details.__class__(form, min_entries=1, max_entries=20)
    for detail in purchase_order.details:
        detail_form = form.details.append_entry()
        detail_form.id.data = detail.id
        detail_form.product_name.data = detail.product_name
        detail_form.quantity.data = float(detail.quantity)
        detail_form.unit_price.data = float(detail.unit_price)
        detail_form.amount.data = float(detail.amount)
        detail_form.account_id.data = detail.account_id or 0
    
    if form.validate_on_submit():
        try:
            # 更新采购订单基本信息
            purchase_order.po_number = form.po_number.data
            purchase_order.order_date = form.order_date.data
            purchase_order.supplier_id = form.supplier_id.data
            purchase_order.created_by = form.created_by.data
            
            # 更新采购订单明细
            existing_detail_ids = [detail.id for detail in purchase_order.details]
            submitted_detail_ids = []
            total_amount = 0
            
            for detail_form in form.details:
                if detail_form.product_name.data and detail_form.quantity.data > 0 and detail_form.unit_price.data > 0:
                    amount = detail_form.quantity.data * detail_form.unit_price.data
                    
                    if hasattr(detail_form, 'id') and detail_form.id.data and detail_form.id.data in existing_detail_ids:
                        # 更新现有明细
                        detail = PurchaseOrderDetail.query.get(detail_form.id.data)
                        detail.product_name = detail_form.product_name.data
                        detail.quantity = detail_form.quantity.data
                        detail.unit_price = detail_form.unit_price.data
                        detail.amount = amount
                        detail.account_id = detail_form.account_id.data if detail_form.account_id.data != 0 else None
                        submitted_detail_ids.append(detail.id)
                    else:
                        # 创建新明细
                        detail = PurchaseOrderDetail(
                            purchase_order_id=purchase_order.id,
                            product_name=detail_form.product_name.data,
                            quantity=detail_form.quantity.data,
                            unit_price=detail_form.unit_price.data,
                            amount=amount,
                            account_id=detail_form.account_id.data if detail_form.account_id.data != 0 else None
                        )
                        db.session.add(detail)
                        submitted_detail_ids.append(detail.id)
                    
                    total_amount += amount
            
            # 删除未提交的明细
            for detail in purchase_order.details:
                if detail.id not in submitted_detail_ids:
                    db.session.delete(detail)
            
            # 更新订单总金额
            purchase_order.total_amount = total_amount
            
            db.session.commit()
            flash('采购订单更新成功！', 'success')
            return redirect(url_for('views.purchase_order_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'采购订单更新失败：{str(e)}', 'danger')
    
    return render_template('purchase/edit.html', form=form, purchase_order=purchase_order)

@bp.route('/purchase_orders/delete/<int:po_id>', methods=['POST'])
def delete_purchase_order(po_id):
    purchase_order = PurchaseOrder.query.get_or_404(po_id)
    
    if purchase_order.status != 'draft':
        flash('只有草稿状态的采购订单才能删除！', 'warning')
        return redirect(url_for('views.purchase_order_list'))
    
    try:
        db.session.delete(purchase_order)
        db.session.commit()
        flash('采购订单删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'采购订单删除失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.purchase_order_list'))

@bp.route('/purchase_orders/<int:po_id>')
def purchase_order_detail(po_id):
    purchase_order = PurchaseOrder.query.get_or_404(po_id)
    return render_template('purchase/detail.html', purchase_order=purchase_order)
