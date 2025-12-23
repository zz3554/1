from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SelectField, IntegerField, FloatField, TextAreaField, FormField, FieldList, BooleanField, Form
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from app.models import Supplier, Account
from datetime import datetime

class PurchaseOrderDetailForm(Form):
    product_name = StringField('产品名称', validators=[
        DataRequired('请输入产品名称'),
        Length(max=100, message='产品名称不能超过100个字符')
    ])
    quantity = FloatField('数量', validators=[
        DataRequired('请输入数量'),
        NumberRange(min=0.01, message='数量必须大于0')
    ])
    unit_price = FloatField('单价', validators=[
        DataRequired('请输入单价'),
        NumberRange(min=0.01, message='单价必须大于0')
    ])
    amount = FloatField('金额', render_kw={'readonly': True})
    account_id = SelectField('会计科目', coerce=int)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 加载会计科目选项
        self.account_id.choices = [(0, '请选择科目')] + [(account.id, f'{account.code} - {account.name}') for account in Account.query.order_by(Account.code).all()]

class PurchaseOrderForm(FlaskForm):
    po_number = StringField('采购订单号', validators=[
        DataRequired('请输入采购订单号'),
        Length(max=20, message='采购订单号不能超过20个字符')
    ])
    order_date = DateField('订单日期', validators=[
        DataRequired('请选择订单日期')
    ])
    supplier_id = SelectField('供应商', coerce=int, validators=[
        DataRequired('请选择供应商')
    ])
    created_by = StringField('制单人', validators=[
        DataRequired('请输入制单人姓名'),
        Length(max=50, message='制单人姓名不能超过50个字符')
    ])
    status = StringField('状态', render_kw={'readonly': True})
    total_amount = FloatField('总金额', render_kw={'readonly': True})
    
    details = FieldList(FormField(PurchaseOrderDetailForm), min_entries=1, max_entries=20)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 设置默认日期
        if not self.order_date.data:
            self.order_date.data = datetime.today().date()
        # 加载供应商选项
        self.supplier_id.choices = [(0, '请选择供应商')] + [(supplier.id, f'{supplier.supplier_code} - {supplier.name}') for supplier in Supplier.query.order_by(Supplier.supplier_code).all()]
