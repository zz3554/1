import pytest
from app import db
from app.models import Voucher, Account
from datetime import datetime

def test_voucher_list_page(test_client):
    """测试凭证列表页面"""
    response = test_client.get('/vouchers')
    assert response.status_code == 200
    assert b'凭证列表' in response.data
    assert b'新建凭证' in response.data

def test_create_voucher_page(test_client):
    """测试新建凭证页面"""
    response = test_client.get('/vouchers/create')
    assert response.status_code == 200
    assert b'新建凭证' in response.data
    assert b'凭证号' in response.data
    assert b'凭证日期' in response.data
    assert b'凭证明细' in response.data

def test_create_voucher(test_client):
    """测试创建凭证功能"""
    with test_client.application.app_context():
        # 获取测试科目
        cash_account = Account.query.filter_by(code="1001").first()
        revenue_account = Account.query.filter_by(code="6001").first()
        
        # 提交创建凭证的表单数据
        response = test_client.post('/vouchers/create', data={
            'voucher_number': 'TEST-PZ-001',
            'voucher_date': '2025-12-22',
            'summary': '测试创建凭证',
            'prepared_by': '测试用户',
            'details-0-account_id': str(cash_account.id),
            'details-0-debit': '500.00',
            'details-0-credit': '0.00',
            'details-0-description': '销售商品收到现金',
            'details-1-account_id': str(revenue_account.id),
            'details-1-debit': '0.00',
            'details-1-credit': '500.00',
            'details-1-description': '主营业务收入',
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'凭证创建成功！' in response.data
        
        # 验证凭证是否创建成功
        voucher = Voucher.query.filter_by(voucher_number='TEST-PZ-001').first()
        assert voucher is not None
        assert voucher.summary == '测试创建凭证'
        assert voucher.total_debit == 500.00
        assert voucher.total_credit == 500.00
        assert voucher.details.count() == 2

def test_voucher_detail_page(test_client):
    """测试凭证详情页面"""
    with test_client.application.app_context():
        # 创建测试凭证
        voucher = Voucher(
            voucher_number='TEST-DETAIL-001',
            voucher_date=datetime(2025, 12, 22),
            summary='测试详情凭证',
            prepared_by='测试用户',
            status='draft'
        )
        db.session.add(voucher)
        db.session.commit()
        
        # 访问凭证详情页面
        response = test_client.get(f'/vouchers/{voucher.id}')
        assert response.status_code == 200
        assert b'凭证详情' in response.data
        assert b'TEST-DETAIL-001' in response.data
        assert b'测试详情凭证' in response.data

def test_edit_voucher_page(test_client):
    """测试编辑凭证页面"""
    with test_client.application.app_context():
        # 创建测试凭证
        voucher = Voucher(
            voucher_number='TEST-EDIT-001',
            voucher_date=datetime(2025, 12, 22),
            summary='测试编辑凭证',
            prepared_by='测试用户',
            status='draft'
        )
        db.session.add(voucher)
        db.session.commit()
        
        # 访问编辑凭证页面
        response = test_client.get(f'/vouchers/edit/{voucher.id}')
        assert response.status_code == 200
        assert b'编辑凭证' in response.data
        assert b'TEST-EDIT-001' in response.data
        assert b'测试编辑凭证' in response.data
