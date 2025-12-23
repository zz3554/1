from app import db
from datetime import datetime

class Account(db.Model):
    __tablename__ = 'accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(20), nullable=False)  # 资产、负债、权益、收入、费用
    type = db.Column(db.String(20), nullable=False)        # 明细科目、汇总科目
    parent_id = db.Column(db.Integer, db.ForeignKey('accounts.id'))
    balance_direction = db.Column(db.String(10), nullable=False)  # 借、贷
    status = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    parent = db.relationship('Account', remote_side=[id], backref='children')
    voucher_details = db.relationship('VoucherDetail', backref='account', lazy='dynamic')
    
    def __repr__(self):
        return f'<Account {self.code} - {self.name}>'
