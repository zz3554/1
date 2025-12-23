from app import db
from datetime import datetime

class TaxDeclaration(db.Model):
    __tablename__ = 'tax_declarations'
    
    id = db.Column(db.Integer, primary_key=True)
    declaration_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    period = db.Column(db.String(10), nullable=False, index=True)  # 格式：YYYY-MM
    declaration_date = db.Column(db.Date, nullable=False)
    tax_type = db.Column(db.String(50), nullable=False)  # 增值税、所得税、印花税等
    status = db.Column(db.String(20), default='draft')  # draft, submitted, approved, paid
    total_amount = db.Column(db.Numeric(12, 2), default=0)
    paid_amount = db.Column(db.Numeric(12, 2), default=0)
    payment_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_by = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @classmethod
    def generate_declaration_code(cls, tax_type, period):
        """自动生成申报单号，格式：TAX-YYYYMM-0001"""
        # 基础部分：TAX-YYYYMM
        base_part = f"TAX-{period.replace('-', '')}"
        
        # 查找当前期间最大的申报单号
        max_declaration = cls.query.filter(
            cls.declaration_code.like(f"{base_part}%"),
            cls.tax_type == tax_type
        ).order_by(cls.declaration_code.desc()).first()
        
        if max_declaration:
            # 提取序号部分并加1
            try:
                seq_part = max_declaration.declaration_code.split('-')[2]
                seq = int(seq_part) + 1
            except (IndexError, ValueError):
                seq = 1
        else:
            seq = 1
        
        # 格式化序号为4位
        seq_part = f"{seq:04d}"
        
        return f"{base_part}-{seq_part}"
    
    def __repr__(self):
        return f'<TaxDeclaration {self.declaration_code} - {self.tax_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'declaration_code': self.declaration_code,
            'period': self.period,
            'declaration_date': self.declaration_date.isoformat(),
            'tax_type': self.tax_type,
            'status': self.status,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'paid_amount': float(self.paid_amount) if self.paid_amount else 0,
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'notes': self.notes,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
