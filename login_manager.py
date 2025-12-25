"""
登录管理器
"""
from flask_login import LoginManager
from models import User

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = '请先登录以访问此页面'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    """加载用户的回调函数"""
    return User.query.get(int(user_id))