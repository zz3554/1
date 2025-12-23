from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, BooleanField, HiddenField
from wtforms.validators import DataRequired, Length, Optional

class AccountForm(FlaskForm):
    code = StringField('科目编码', validators=[
        DataRequired('请输入科目编码'),
        Length(max=20, message='科目编码不能超过20个字符')
    ])
    name = StringField('科目名称', validators=[
        DataRequired('请输入科目名称'),
        Length(max=100, message='科目名称不能超过100个字符')
    ])
    category = SelectField('科目类别', choices=[
        ('资产', '资产'), ('负债', '负债'), ('权益', '权益'), ('收入', '收入'), ('费用', '费用')
    ], validators=[DataRequired('请选择科目类别')])
    type = SelectField('科目类型', choices=[
        ('明细科目', '明细科目'), ('汇总科目', '汇总科目')
    ], validators=[DataRequired('请选择科目类型')])
    parent_id = SelectField('上级科目', coerce=int, validators=[Optional()])
    balance_direction = SelectField('余额方向', choices=[
        ('借', '借'), ('贷', '贷')
    ], validators=[DataRequired('请选择余额方向')])
    status = BooleanField('状态', default=True)