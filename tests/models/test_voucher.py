import pytest
from app import db
from app.models import Voucher, VoucherDetail, Account
from datetime import datetime

def test_voucher_creation(test_client):
    """测试凭证创建功能"""
    with test_client.application.app_context():
        # 获取测试科目
        cash_account = Account.query.filter_by(code="1001").first()
        revenue_account = Account.query.filter_by(code="6001").first()
        
        # 创建测试凭证
        voucher = Voucher(
            voucher_number="TEST-001",
            voucher_date=datetime(2025, 12, 22),
            summary="测试凭证摘要",
            prepared_by="测试用户",
            status="draft"
        )
        db.session.add(voucher)
        db.session.flush()
        
        # 创建测试凭证明细
        detail1 = VoucherDetail(
            voucher_id=voucher.id,
            account_id=cash_account.id,
            debit=1000.00,
            credit=0.00,
            description="测试借方"
        )
        detail2 = VoucherDetail(
            voucher_id=voucher.id,
            account_id=revenue_account.id,
            debit=0.00,
            credit=1000.00,
            description="测试贷方"
        )
        db.session.add_all([detail1, detail2])
        
        # 更新凭证合计
        voucher.update_totals()
        db.session.commit()
        
        # 验证凭证数据
        assert voucher.voucher_number == "TEST-001"
        assert voucher.voucher_date == datetime(2025, 12, 22)
        assert voucher.summary == "测试凭证摘要"
        assert voucher.total_debit == 1000.00
        assert voucher.total_credit == 1000.00
        assert voucher.is_balanced() == True
        assert voucher.details.count() == 2

def test_voucher_balance_validation(test_client):
    """测试凭证借贷平衡验证"""
    with test_client.application.app_context():
        # 获取测试科目
        cash_account = Account.query.filter_by(code="1001").first()
        revenue_account = Account.query.filter_by(code="6001").first()
        expense_account = Account.query.filter_by(code="6602").first()
        
        # 创建不平衡的测试凭证
        voucher = Voucher(
            voucher_number="TEST-002",
            voucher_date=datetime(2025, 12, 22),
            summary="不平衡测试凭证",
            prepared_by="测试用户",
            status="draft"
        )
        db.session.add(voucher)
        db.session.flush()
        
        # 创建不平衡的凭证明细
        detail1 = VoucherDetail(
            voucher_id=voucher.id,
            account_id=cash_account.id,
            debit=1000.00,
            credit=0.00,
            description="测试借方"
        )
        detail2 = VoucherDetail(
            voucher_id=voucher.id,
            account_id=revenue_account.id,
            debit=0.00,
            credit=500.00,
            description="测试贷方"
        )
        detail3 = VoucherDetail(
            voucher_id=voucher.id,
            account_id=expense_account.id,
            debit=200.00,
            credit=0.00,
            description="测试借方"
        )
        db.session.add_all([detail1, detail2, detail3])
        
        # 更新凭证合计
        voucher.update_totals()
        db.session.commit()
        
        # 验证凭证不平衡
        assert voucher.total_debit == 1200.00
        assert voucher.total_credit == 500.00
        assert voucher.is_balanced() == False

def test_voucher_detail_amount_validation(test_client):
    """测试凭证明细金额验证"""
    with test_client.application.app_context():
        # 获取测试科目
        cash_account = Account.query.filter_by(code="1001").first()
        
        # 创建凭证明细
        # 测试1: 借方和贷方都有金额（无效）
        detail1 = VoucherDetail(
            account_id=cash_account.id,
            debit=100.00,
            credit=100.00,
            description="测试金额"
        )
        assert detail1.validate_amount() == False
        
        # 测试2: 借方和贷方都没有金额（无效）
        detail2 = VoucherDetail(
            account_id=cash_account.id,
            debit=0.00,
            credit=0.00,
            description="测试金额"
        )
        assert detail2.validate_amount() == False
        
        # 测试3: 只有借方有金额（有效）
        detail3 = VoucherDetail(
            account_id=cash_account.id,
            debit=100.00,
            credit=0.00,
            description="测试金额"
        )
        assert detail3.validate_amount() == True
        
        # 测试4: 只有贷方有金额（有效）
        detail4 = VoucherDetail(
            account_id=cash_account.id,
            debit=0.00,
            credit=100.00,
            description="测试金额"
        )
        assert detail4.validate_amount() == True
