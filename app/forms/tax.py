from flask_wtf import FlaskForm
from wtforms import StringField, DateField, SelectField, DecimalField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange
from datetime import datetime, date

class TaxDeclarationForm(FlaskForm):
    declaration_code = StringField('申报单号', validators=[Length(max=20)])
    period = StringField('申报期间', validators=[DataRequired(), Length(max=10)])
    declaration_date = DateField('申报日期', validators=[DataRequired()], default=date.today)
    
    # 税务类型选择
    TAX_TYPES = [
        ('增值税', '增值税'),
        ('企业所得税', '企业所得税'),
        ('个人所得税', '个人所得税'),
        ('城市维护建设税', '城市维护建设税'),
        ('教育费附加', '教育费附加'),
        ('地方教育附加', '地方教育附加'),
        ('印花税', '印花税'),
        ('房产税', '房产税'),
        ('城镇土地使用税', '城镇土地使用税'),
        ('其他', '其他')
    ]
    tax_type = SelectField('税务类型', choices=TAX_TYPES, validators=[DataRequired()])
    
    # 申报状态选择
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('approved', '已审批'),
        ('paid', '已缴纳')
    ]
    status = SelectField('申报状态', choices=STATUS_CHOICES, validators=[DataRequired()])
    
    total_amount = DecimalField('申报金额', validators=[DataRequired(), NumberRange(min=0)], places=2, default=0)
    paid_amount = DecimalField('已缴金额', validators=[NumberRange(min=0)], places=2, default=0)
    payment_date = DateField('缴纳日期')
    notes = TextAreaField('备注', validators=[Length(max=1000)])
    created_by = StringField('申报人', validators=[DataRequired(), Length(max=50)], default='系统管理员')
    
    submit = SubmitField('提交')
    
    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False
        
        # 检查申报期间格式是否为YYYY-MM
        if len(self.period.data) != 7 or self.period.data[4] != '-':
            self.period.errors.append('申报期间格式应为YYYY-MM')
            return False
        
        try:
            year = int(self.period.data[:4])
            month = int(self.period.data[5:])
            if year < 2000 or year > datetime.now().year + 1:
                self.period.errors.append('年份范围不正确')
                return False
            if month < 1 or month > 12:
                self.period.errors.append('月份必须在1-12之间')
                return False
        except ValueError:
            self.period.errors.append('申报期间格式不正确')
            return False
        
        # 如果已缴纳，必须填写缴纳日期
        if self.status.data == 'paid' and not self.payment_date.data:
            self.payment_date.errors.append('已缴纳状态必须填写缴纳日期')
            return False
        
        # 如果已缴纳，已缴金额必须等于申报金额
        if self.status.data == 'paid' and self.paid_amount.data != self.total_amount.data:
            self.paid_amount.errors.append('已缴金额必须等于申报金额')
            return False
        
        # 已缴金额不能大于申报金额
        if self.paid_amount.data > self.total_amount.data:
            self.paid_amount.errors.append('已缴金额不能大于申报金额')
            return False
        
        return True
