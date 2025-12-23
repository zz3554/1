from app import db
from datetime import datetime
import hashlib

class Voucher(db.Model):
    __tablename__ = 'vouchers'
    
    id = db.Column(db.Integer, primary_key=True)
    voucher_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    voucher_date = db.Column(db.Date, nullable=False, index=True)
    summary = db.Column(db.String(200), nullable=False)
    total_debit = db.Column(db.Numeric(18, 2), default=0.00)
    total_credit = db.Column(db.Numeric(18, 2), default=0.00)
    prepared_by = db.Column(db.String(50))
    checked_by = db.Column(db.String(50))
    approved_by = db.Column(db.String(50))
    posted_by = db.Column(db.String(50))
    status = db.Column(db.String(20), default='draft')  # draft, checked, approved, posted, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    details = db.relationship('VoucherDetail', backref='voucher', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Voucher {self.voucher_number} - {self.voucher_date}>'
    
    def is_balanced(self):
        """检查凭证是否借贷平衡"""
        return self.total_debit == self.total_credit
    
    def update_totals(self):
        """更新凭证的借贷合计金额"""
        self.total_debit = db.session.query(db.func.sum(VoucherDetail.debit)).filter_by(voucher_id=self.id).scalar() or 0.00
        self.total_credit = db.session.query(db.func.sum(VoucherDetail.credit)).filter_by(voucher_id=self.id).scalar() or 0.00
        return self
    
    @classmethod
    def generate_voucher_number(cls, date=None):
        """自动生成凭证号，格式：YYYYMMDD-0001"""
        if date is None:
            date = datetime.utcnow().date()
        
        # 基础部分：YYYYMMDD
        base_part = date.strftime('%Y%m%d')
        
        # 查找当天最大的凭证号
        max_voucher = cls.query.filter(
            cls.voucher_date == date
        ).order_by(cls.voucher_number.desc()).first()
        
        if max_voucher:
            # 提取序号部分并加1
            try:
                seq_part = max_voucher.voucher_number.split('-')[1]
                seq = int(seq_part) + 1
            except (IndexError, ValueError):
                seq = 1
        else:
            seq = 1
        
        # 格式化序号为4位
        seq_part = f"{seq:04d}"
        
        return f"{base_part}-{seq_part}"
