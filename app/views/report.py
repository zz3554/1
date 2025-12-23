from app.views import bp
from flask import render_template, request
from app.models import Account, Voucher, VoucherDetail
from app import db
from datetime import datetime


@bp.route('/reports')
def report_list():
    return render_template('report/list.html')


@bp.route('/reports/balance_sheet')
def balance_sheet():
    # 资产负债表
    accounts = Account.query.filter_by(status=True).all()
    
    # 计算资产类科目余额
    assets = []
    total_assets = 0
    for account in accounts:
        if account.category == '资产':
            balance = calculate_account_balance(account.id)
            if balance > 0:
                assets.append({'account': account, 'balance': balance})
                total_assets += balance
    
    # 计算负债类科目余额
    liabilities = []
    total_liabilities = 0
    for account in accounts:
        if account.category == '负债':
            balance = calculate_account_balance(account.id)
            if balance > 0:
                liabilities.append({'account': account, 'balance': balance})
                total_liabilities += balance
    
    # 计算权益类科目余额
    equity = []
    total_equity = 0
    for account in accounts:
        if account.category == '权益':
            balance = calculate_account_balance(account.id)
            if balance > 0:
                equity.append({'account': account, 'balance': balance})
                total_equity += balance
    
    return render_template('report/balance_sheet.html', 
                         assets=assets, total_assets=total_assets,
                         liabilities=liabilities, total_liabilities=total_liabilities,
                         equity=equity, total_equity=total_equity)


@bp.route('/reports/profit_loss')
def profit_loss():
    # 利润表
    accounts = Account.query.filter_by(status=True).all()
    
    # 计算收入类科目余额
    income = []
    total_income = 0
    for account in accounts:
        if account.category == '收入':
            balance = calculate_account_balance(account.id)
            if balance > 0:
                income.append({'account': account, 'balance': balance})
                total_income += balance
    
    # 计算费用类科目余额
    expenses = []
    total_expenses = 0
    for account in accounts:
        if account.category == '费用':
            balance = calculate_account_balance(account.id)
            if balance > 0:
                expenses.append({'account': account, 'balance': balance})
                total_expenses += balance
    
    # 计算利润
    profit = total_income - total_expenses
    
    return render_template('report/profit_loss.html', 
                         income=income, total_income=total_income,
                         expenses=expenses, total_expenses=total_expenses,
                         profit=profit)


@bp.route('/reports/account_balance')
def account_balance():
    # 科目余额表
    accounts = Account.query.filter_by(status=True).order_by(Account.code).all()
    account_balances = []
    
    for account in accounts:
        balance = calculate_account_balance(account.id)
        if balance != 0:
            account_balances.append({'account': account, 'balance': balance})
    
    return render_template('report/account_balance.html', account_balances=account_balances)


def calculate_account_balance(account_id):
    """计算科目余额"""
    account = Account.query.get(account_id)
    if not account:
        return 0
    
    # 查询该科目所有的凭证明细
    details = VoucherDetail.query.filter_by(account_id=account_id).all()
    
    balance = 0
    for detail in details:
        if account.balance_direction == '借':
            balance += detail.debit - detail.credit
        else:
            balance += detail.credit - detail.debit
    
    return balance


@bp.route('/reports/cash_flow')
def cash_flow_statement():
    # 现金流量表
    # 获取所有科目
    accounts = Account.query.filter_by(status=True).all()
    
    # 构建科目映射字典，方便快速查找
    account_map = {}
    for account in accounts:
        account_map[account.code] = account
    
    # 计算经营活动现金流量
    operating_cash_flow = {
        'inflows': [],
        'outflows': [],
        'net_amount': 0
    }
    
    # 经营活动现金流入
    # 销售商品、提供劳务收到的现金
    if '1122' in account_map:  # 应收账款
        receivable_balance = calculate_account_balance(account_map['1122'].id)
        if receivable_balance < 0:
            operating_cash_flow['inflows'].append({
                'name': '销售商品、提供劳务收到的现金',
                'amount': abs(receivable_balance)
            })
            operating_cash_flow['net_amount'] += abs(receivable_balance)
    
    # 其他业务收入
    if '6051' in account_map:  # 其他业务收入
        other_income_balance = calculate_account_balance(account_map['6051'].id)
        if other_income_balance > 0:
            operating_cash_flow['inflows'].append({
                'name': '其他业务收入',
                'amount': other_income_balance
            })
            operating_cash_flow['net_amount'] += other_income_balance
    
    # 经营活动现金流出
    # 购买商品、接受劳务支付的现金
    if '2202' in account_map:  # 应付账款
        payable_balance = calculate_account_balance(account_map['2202'].id)
        if payable_balance < 0:
            operating_cash_flow['outflows'].append({
                'name': '购买商品、接受劳务支付的现金',
                'amount': abs(payable_balance)
            })
            operating_cash_flow['net_amount'] -= abs(payable_balance)
    
    # 支付给职工以及为职工支付的现金
    if '2211' in account_map:  # 应付职工薪酬
        salary_balance = calculate_account_balance(account_map['2211'].id)
        if salary_balance < 0:
            operating_cash_flow['outflows'].append({
                'name': '支付给职工以及为职工支付的现金',
                'amount': abs(salary_balance)
            })
            operating_cash_flow['net_amount'] -= abs(salary_balance)
    
    # 支付的各项税费
    if '2221' in account_map:  # 应交税费
        tax_balance = calculate_account_balance(account_map['2221'].id)
        if tax_balance < 0:
            operating_cash_flow['outflows'].append({
                'name': '支付的各项税费',
                'amount': abs(tax_balance)
            })
            operating_cash_flow['net_amount'] -= abs(tax_balance)
    
    # 支付的其他与经营活动有关的现金
    if '6601' in account_map:  # 销售费用
        sales_expense_balance = calculate_account_balance(account_map['6601'].id)
        if sales_expense_balance > 0:
            operating_cash_flow['outflows'].append({
                'name': '销售费用',
                'amount': sales_expense_balance
            })
            operating_cash_flow['net_amount'] -= sales_expense_balance
    
    if '6602' in account_map:  # 管理费用
        management_expense_balance = calculate_account_balance(account_map['6602'].id)
        if management_expense_balance > 0:
            operating_cash_flow['outflows'].append({
                'name': '管理费用',
                'amount': management_expense_balance
            })
            operating_cash_flow['net_amount'] -= management_expense_balance
    
    # 计算投资活动现金流量
    investing_cash_flow = {
        'inflows': [],
        'outflows': [],
        'net_amount': 0
    }
    
    # 投资活动现金流出
    if '1601' in account_map:  # 固定资产
        fixed_asset_balance = calculate_account_balance(account_map['1601'].id)
        if fixed_asset_balance > 0:
            investing_cash_flow['outflows'].append({
                'name': '购建固定资产、无形资产和其他长期资产支付的现金',
                'amount': fixed_asset_balance
            })
            investing_cash_flow['net_amount'] -= fixed_asset_balance
    
    # 计算筹资活动现金流量
    financing_cash_flow = {
        'inflows': [],
        'outflows': [],
        'net_amount': 0
    }
    
    if '2001' in account_map:  # 短期借款
        loan_balance = calculate_account_balance(account_map['2001'].id)
        if loan_balance > 0:
            financing_cash_flow['inflows'].append({
                'name': '取得借款收到的现金',
                'amount': loan_balance
            })
            financing_cash_flow['net_amount'] += loan_balance
        elif loan_balance < 0:
            financing_cash_flow['outflows'].append({
                'name': '偿还债务支付的现金',
                'amount': abs(loan_balance)
            })
            financing_cash_flow['net_amount'] -= abs(loan_balance)
    
    # 计算现金及现金等价物净增加额
    cash_equivalents = 0
    if '1001' in account_map:  # 库存现金
        cash_equivalents += calculate_account_balance(account_map['1001'].id)
    if '1002' in account_map:  # 银行存款
        cash_equivalents += calculate_account_balance(account_map['1002'].id)
    
    # 计算总现金流量
    total_cash_flow = operating_cash_flow['net_amount'] + investing_cash_flow['net_amount'] + financing_cash_flow['net_amount']
    
    return render_template('report/cash_flow.html',
                         operating_cash_flow=operating_cash_flow,
                         investing_cash_flow=investing_cash_flow,
                         financing_cash_flow=financing_cash_flow,
                         cash_equivalents=cash_equivalents,
                         total_cash_flow=total_cash_flow)