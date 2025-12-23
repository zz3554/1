import pytest
from app import app, db
from app.models import Account, Voucher, VoucherDetail
from datetime import datetime
import os

@pytest.fixture(scope='module')
def test_client():
    # 配置测试环境
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:password@localhost/caiwuxitong_test'
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    with app.test_client() as testing_client:
        with app.app_context():
            # 创建测试数据库表
            db.create_all()
            
            # 添加测试数据
            setup_test_data()
            
            yield testing_client  # 测试完成后继续执行
            
            # 清理测试数据库
            db.session.remove()
            db.drop_all()

def setup_test_data():
    # 添加测试科目数据
    if Account.query.count() == 0:
        accounts = [
            Account(code="1001", name="库存现金", category="资产", type="明细科目", balance_direction="借"),
            Account(code="1002", name="银行存款", category="资产", type="明细科目", balance_direction="借"),
            Account(code="6001", name="主营业务收入", category="收入", type="明细科目", balance_direction="贷"),
            Account(code="6602", name="管理费用", category="费用", type="明细科目", balance_direction="借"),
        ]
        db.session.add_all(accounts)
        db.session.commit()
