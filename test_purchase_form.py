from app import app
from app.forms import PurchaseOrderForm
from datetime import date

with app.app_context():
    # Create a test form with sample data
    form = PurchaseOrderForm()
    
    # Set form data
    form.po_number.data = "PO001"
    form.order_date.data = date.today()
    form.supplier_id.data = 1  # Assuming supplier with ID 1 exists
    form.created_by.data = "Test User"
    
    # Add a detail
    detail = form.details[0]
    detail.product_name.data = "Test Product"
    detail.quantity.data = 10
    detail.unit_price.data = 50.0
    detail.amount.data = 500.0
    detail.account_id.data = 1  # Assuming account with ID 1 exists
    
    # Validate the form
    print("Form validation result:", form.validate())
    
    # Print errors if any
    if not form.validate():
        print("\nForm errors:")
        for field_name, errors in form.errors.items():
            print(f"{field_name}: {errors}")
        
        # Print details errors
        print("\nDetails errors:")
        for i, detail_form in enumerate(form.details):
            if detail_form.errors:
                print(f"Detail {i}:")
                for field_name, errors in detail_form.errors.items():
                    print(f"  {field_name}: {errors}")
    
    # Check if there are suppliers available
    from app.models import Supplier
    from app import db
    suppliers = Supplier.query.all()
    print(f"\nAvailable suppliers: {len(suppliers)}")
    for supplier in suppliers:
        print(f"  Supplier ID: {supplier.id}, Name: {supplier.name}")
    
    # Check if there are accounts available
    from app.models import Account
    accounts = Account.query.all()
    print(f"\nAvailable accounts: {len(accounts)}")
    for account in accounts[:5]:  # Show first 5 accounts
        print(f"  Account ID: {account.id}, Code: {account.code}, Name: {account.name}")