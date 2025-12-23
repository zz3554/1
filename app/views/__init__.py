from flask import Blueprint

bp = Blueprint('views', __name__, template_folder='templates')

from app.views import voucher
from app.views import supplier
from app.views import purchase
from app.views import tax
from app.views import account
from app.views import report
from app.views import auth
