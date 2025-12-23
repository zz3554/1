from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app import db
from app.views import bp
from app.forms import VoucherForm
from app.models import Voucher, VoucherDetail
from datetime import datetime

@bp.route('/')
def index():
    return redirect(url_for('views.voucher_list'))

@bp.route('/vouchers')
@login_required
def voucher_list():
    vouchers = Voucher.query.order_by(Voucher.voucher_date.desc(), Voucher.voucher_number.desc()).all()
    return render_template('voucher/list.html', vouchers=vouchers)

@bp.route('/vouchers/create', methods=['GET', 'POST'])
@login_required
def create_voucher():
    form = VoucherForm()
    # 设置默认日期
    if not form.voucher_date.data:
        form.voucher_date.data = datetime.today().date()
    # 自动生成凭证号
    if not form.voucher_number.data:
        form.voucher_number.data = Voucher.generate_voucher_number(form.voucher_date.data)
    
    if form.validate_on_submit():
        try:
            # 创建凭证
            voucher = Voucher(
                voucher_number=form.voucher_number.data,
                voucher_date=form.voucher_date.data,
                summary=form.summary.data,
                prepared_by=form.prepared_by.data,
                status='draft'
            )
            db.session.add(voucher)
            db.session.flush()  # 获取voucher.id
            
            # 创建凭证明细
            total_debit = 0
            total_credit = 0
            for detail_form in form.details:
                if detail_form.account_id.data and (detail_form.debit.data > 0 or detail_form.credit.data > 0):
                    detail = VoucherDetail(
                        voucher_id=voucher.id,
                        account_id=detail_form.account_id.data,
                        debit=detail_form.debit.data or 0,
                        credit=detail_form.credit.data or 0,
                        description=detail_form.description.data
                    )
                    total_debit += detail.debit
                    total_credit += detail.credit
                    db.session.add(detail)
            
            # 更新凭证借贷合计
            voucher.total_debit = total_debit
            voucher.total_credit = total_credit
            
            db.session.commit()
            flash('凭证创建成功！', 'success')
            return redirect(url_for('views.voucher_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'凭证创建失败：{str(e)}', 'danger')
    
    return render_template('voucher/create.html', form=form)

@bp.route('/vouchers/edit/<int:voucher_id>', methods=['GET', 'POST'])
@login_required
def edit_voucher(voucher_id):
    voucher = Voucher.query.get_or_404(voucher_id)
    
    # 初始化表单数据
    form = VoucherForm(obj=voucher)
    
    # 清除默认的明细字段列表，添加现有明细
    form.details = form.details.__class__(form, min_entries=2, max_entries=20)
    for detail in voucher.details.all():
        detail_form = form.details.append_entry()
        detail_form.id.data = detail.id
        detail_form.account_id.data = detail.account_id
        detail_form.debit.data = detail.debit
        detail_form.credit.data = detail.credit
        detail_form.description.data = detail.description
    
    if form.validate_on_submit():
        try:
            # 更新凭证基本信息
            voucher.voucher_number = form.voucher_number.data
            voucher.voucher_date = form.voucher_date.data
            voucher.summary = form.summary.data
            voucher.prepared_by = form.prepared_by.data
            
            # 更新凭证明细
            existing_detail_ids = [detail.id for detail in voucher.details.all()]
            submitted_detail_ids = []
            total_debit = 0
            total_credit = 0
            
            for detail_form in form.details:
                if detail_form.account_id.data and (detail_form.debit.data > 0 or detail_form.credit.data > 0):
                    if detail_form.id.data and detail_form.id.data in existing_detail_ids:
                        # 更新现有明细
                        detail = VoucherDetail.query.get(detail_form.id.data)
                        detail.account_id = detail_form.account_id.data
                        detail.debit = detail_form.debit.data or 0
                        detail.credit = detail_form.credit.data or 0
                        detail.description = detail_form.description.data
                        submitted_detail_ids.append(detail.id)
                    else:
                        # 创建新明细
                        detail = VoucherDetail(
                            voucher_id=voucher.id,
                            account_id=detail_form.account_id.data,
                            debit=detail_form.debit.data or 0,
                            credit=detail_form.credit.data or 0,
                            description=detail_form.description.data
                        )
                        db.session.add(detail)
                        submitted_detail_ids.append(detail.id)
                    
                    total_debit += detail.debit
                    total_credit += detail.credit
            
            # 删除未提交的明细
            for detail in voucher.details.all():
                if detail.id not in submitted_detail_ids:
                    db.session.delete(detail)
            
            # 更新凭证借贷合计
            voucher.total_debit = total_debit
            voucher.total_credit = total_credit
            
            db.session.commit()
            flash('凭证更新成功！', 'success')
            return redirect(url_for('views.voucher_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'凭证更新失败：{str(e)}', 'danger')
    
    return render_template('voucher/edit.html', form=form, voucher=voucher)

@bp.route('/vouchers/delete/<int:voucher_id>', methods=['POST'])
@login_required
def delete_voucher(voucher_id):
    voucher = Voucher.query.get_or_404(voucher_id)
    
    if voucher.status != 'draft':
        flash('只有草稿状态的凭证才能删除！', 'warning')
        return redirect(url_for('views.voucher_list'))
    
    try:
        db.session.delete(voucher)
        db.session.commit()
        flash('凭证删除成功！', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'凭证删除失败：{str(e)}', 'danger')
    
    return redirect(url_for('views.voucher_list'))

@bp.route('/vouchers/<int:voucher_id>')
@login_required
def voucher_detail(voucher_id):
    voucher = Voucher.query.get_or_404(voucher_id)
    return render_template('voucher/detail.html', voucher=voucher)
