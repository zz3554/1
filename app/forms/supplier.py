from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, Optional, Regexp

class SupplierForm(FlaskForm):
    supplier_code = StringField('供应商编码', validators=[
        DataRequired('请输入供应商编码'),
        Length(max=20, message='供应商编码不能超过20个字符')
    ])
    name = StringField('供应商名称', validators=[
        DataRequired('请输入供应商名称'),
        Length(max=100, message='供应商名称不能超过100个字符')
    ])
    contact_person = StringField('联系人', validators=[
        Optional(),
        Length(max=50, message='联系人姓名不能超过50个字符')
    ])
    phone = StringField('联系电话', validators=[
        Optional(),
        Regexp(r'^\d{11}$', message='请输入有效的手机号码')
    ])
    email = StringField('电子邮箱', validators=[
        Optional(),
        Email(message='请输入有效的电子邮箱地址'),
        Length(max=100, message='电子邮箱地址不能超过100个字符')
    ])
    address = TextAreaField('地址', validators=[
        Optional(),
        Length(max=200, message='地址不能超过200个字符')
    ])
    tax_id = StringField('纳税人识别号', validators=[
        Optional(),
        Length(max=50, message='纳税人识别号不能超过50个字符')
    ])
    bank_account = StringField('银行账号', validators=[
        Optional(),
        Length(max=100, message='银行账号不能超过100个字符')
    ])
    bank_name = StringField('开户银行', validators=[
        Optional(),
        Length(max=100, message='开户银行名称不能超过100个字符')
    ])
    status = BooleanField('状态', default=True)
