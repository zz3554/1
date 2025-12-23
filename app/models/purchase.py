from app import db
from datetime import datetime
from app.models.supplier import Supplier
from app.models.account import Account

class PurchaseOrder(db.Model):
    __tablename__ = 'purchase_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    order_date = db.Column(db.Date, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), default=0)
    status = db.Column(db.String(20), default='draft')  # draft, submitted, approved, received, invoiced, closed
    created_by = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    supplier = db.relationship('Supplier', backref=db.backref('purchase_orders', lazy=True))
    details = db.relationship('PurchaseOrderDetail', backref='purchase_order', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<PurchaseOrder {self.po_number}>'

class PurchaseOrderDetail(db.Model):
    __tablename__ = 'purchase_order_details'
    
    id = db.Column(db.Integer, primary_key=True)
    purchase_order_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    amount = db.Column(db.Numeric(10, 2), default=0)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=True)
    
    # 关系
    account = db.relationship('Account', backref=db.backref('purchase_order_details', lazy=True))
    
    def __repr__(self):
        return f'<PurchaseOrderDetail {self.product_name}>'
