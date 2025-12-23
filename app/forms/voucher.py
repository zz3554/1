from flask_wtf import FlaskForm
from wtforms import StringField, DateField, TextAreaField, SelectField, DecimalField, FormField, FieldList, HiddenField
from wtforms.validators import DataRequired, Optional, Length, NumberRange
from app.models import Account
from datetime import datetime

class VoucherDetailForm(FlaskForm):
    id = HiddenField()
    account_id = SelectField('科目', validators=[DataRequired('请选择科目')], coerce=int)
    debit = DecimalField('借方金额', validators=[Optional(), NumberRange(min=0, message='金额不能为负数')], places=2, default=0.00)
    credit = DecimalField('贷方金额', validators=[Optional(), NumberRange(min=0, message='金额不能为负数')], places=2, default=0.00)
    description = TextAreaField('摘要', validators=[Optional(), Length(max=200)])
    
    def __init__(self, *args, **kwargs):
        super(VoucherDetailForm, self).__init__(*args, **kwargs)
        # 加载科目选择列表
        try:
            self.account_id.choices = [(account.id, f'{account.code} - {account.name}') for account in 
                                      Account.query.order_by(Account.code).all()]
        except Exception as e:
            print(f"Error loading accounts: {type(e).__name__}: {e}")
            # 设置默认空列表，避免页面崩溃
            self.account_id.choices = []

class VoucherForm(FlaskForm):
    voucher_number = StringField('凭证号', validators=[DataRequired('请输入凭证号'), Length(max=20)])
    voucher_date = DateField('凭证日期', validators=[DataRequired('请选择凭证日期')])
    summary = TextAreaField('凭证摘要', validators=[DataRequired('请输入凭证摘要'), Length(max=200)])
    prepared_by = StringField('制单人', validators=[DataRequired('请输入制单人'), Length(max=50)])
    details = FieldList(FormField(VoucherDetailForm), min_entries=2, max_entries=20)
    
    def validate(self, extra_validators=None):
        if not super(VoucherForm, self).validate(extra_validators=extra_validators):
            return False
        
        # 验证凭证明细
        total_debit = 0
        total_credit = 0
        detail_errors = {}
        
        for i, detail in enumerate(self.details):
            if detail.data['debit'] > 0 and detail.data['credit'] > 0:
                detail_errors[f'details-{i}-debit'] = ['借方和贷方不能同时有金额']
                detail_errors[f'details-{i}-credit'] = ['借方和贷方不能同时有金额']
            elif detail.data['debit'] == 0 and detail.data['credit'] == 0:
                detail_errors[f'details-{i}-debit'] = ['必须输入借方或贷方金额']
                detail_errors[f'details-{i}-credit'] = ['必须输入借方或贷方金额']
            else:
                total_debit += detail.data['debit'] or 0
                total_credit += detail.data['credit'] or 0
        
        if detail_errors:
            for field, errors in detail_errors.items():
                if field not in self.errors:
                    self.errors[field] = []
                self.errors[field].extend(errors)
            return False
        
        # 验证借贷平衡
        if total_debit != total_credit:
            self.errors['summary'] = ['凭证借贷不平衡']
            return False
        
        return True
