from flask import Blueprint, request, jsonify, session
from app.models.birth_email_config import BirthEmailConfig

bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        if not username or not password:
            return jsonify({
                'code': 400,
                'message': '用户名和密码不能为空'
            }), 400
        
        # 从数据库读取登录配置
        login_username = BirthEmailConfig.get_value('system.loginUsername', 'libBirthSys')
        login_password = BirthEmailConfig.get_value('system.loginPassword', 'libBirthSys')
        
        # 验证用户名和密码
        if username == login_username and password == login_password:
            # 登录成功，设置session
            session['logged_in'] = True
            session['username'] = username
            return jsonify({
                'code': 200,
                'message': '登录成功',
                'data': {
                    'username': username
                }
            })
        else:
            return jsonify({
                'code': 401,
                'message': '用户名或密码错误'
            }), 401
            
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'登录失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

@bp.route('/logout', methods=['POST'])
def logout():
    """用户退出登录"""
    try:
        session.clear()
        return jsonify({
            'code': 200,
            'message': '退出登录成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'退出登录失败: {str(e)}'
        }), 500

@bp.route('/check', methods=['GET'])
def check_login():
    """检查登录状态"""
    try:
        if session.get('logged_in'):
            return jsonify({
                'code': 200,
                'data': {
                    'logged_in': True,
                    'username': session.get('username')
                }
            })
        else:
            return jsonify({
                'code': 200,
                'data': {
                    'logged_in': False
                }
            })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'检查登录状态失败: {str(e)}'
        }), 500


