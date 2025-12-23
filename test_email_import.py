import sys
print('Python executable:', sys.executable)
print('Python path:', sys.path)
try:
    import email_validator
    print('✓ Successfully imported email_validator')
except ImportError as e:
    print(f'✗ Failed to import email_validator: {e}')
try:
    from wtforms.validators import Email
    print('✓ Successfully imported Email validator from wtforms')
except ImportError as e:
    print(f'✗ Failed to import Email validator: {e}')