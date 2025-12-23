from app import db
from datetime import datetime

class VoucherDetail(db.Model):
    __tablename__ = 'voucher_details'
    
    id = db.Column(db.Integer, primary_key=True)
    voucher_id = db.Column(db.Integer, db.ForeignKey('vouchers.id'), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    debit = db.Column(db.Numeric(18, 2), default=0.00)
    credit = db.Column(db.Numeric(18, 2), default=0.00)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<VoucherDetail Voucher:{self.voucher_id} Account:{self.account_id} Debit:{self.debit} Credit:{self.credit}>'
    
    def validate_amount(self):
        """验证金额是否有效：借方和贷方不能同时有金额，也不能同时都没有金额"""
        if (self.debit > 0 and self.credit > 0) or (self.debit == 0 and self.credit == 0):
            return False
        return True
