from flask import render_template, jsonify
from app import app
import logging
from sqlalchemy.exc import SQLAlchemyError

# 配置日志记录器
logger = logging.getLogger(__name__)
logger.setLevel(logging.ERROR)

# 404错误处理
@app.errorhandler(404)
def page_not_found(error):
    logger.error(f"404错误: {error}")
    return render_template('errors/404.html', error=error), 404

# 500错误处理
@app.errorhandler(500)
def internal_server_error(error):
    logger.error(f"500错误: {error}")
    return render_template('errors/500.html', error=error), 500

# 400错误处理
@app.errorhandler(400)
def bad_request(error):
    logger.error(f"400错误: {error}")
    return render_template('errors/400.html', error=error), 400

# SQLAlchemy错误处理
@app.errorhandler(SQLAlchemyError)
def handle_database_error(error):
    logger.error(f"数据库错误: {error}")
    return render_template('errors/database.html', error=error), 500

# 通用异常处理
@app.errorhandler(Exception)
def handle_generic_error(error):
    import traceback
    logger.error(f"通用错误: {error}\n{traceback.format_exc()}")
    return render_template('errors/generic.html', error=traceback.format_exc()), 500

# AJAX请求错误处理
def handle_ajax_error(error, status_code=500):
    logger.error(f"AJAX错误: {error}")
    return jsonify({
        'success': False,
        'message': str(error),
        'status': status_code
    }), status_code
