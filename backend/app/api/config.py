from flask import Blueprint, request, jsonify
from app.config import Config
import os
from werkzeug.utils import secure_filename

bp = Blueprint('config', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# 邮件配置接口
@bp.route('/email', methods=['GET'])
def get_email_config():
    """获取邮件配置"""
    config = Config.load_config()
    email_config = config.get('email', {})
    # 不返回密码，但返回其他所有配置项（包括smtpHost等）
    safe_config = {k: v for k, v in email_config.items() if k != 'emailPwd'}
    return jsonify({'code': 200, 'data': safe_config})

@bp.route('/email', methods=['POST'])
def update_email_config():
    """更新邮件配置"""
    data = request.json
    
    config = Config.load_config()
    
    # 更新邮件配置
    if 'email' not in config:
        config['email'] = {}
    
    # 只更新提供的字段（包括smtpHost）
    for key in ['emailAdr', 'emailPwd', 'emailPort', 'smtpHost', 'emailSubject', 'emailContent', 
                'senderName', 'needBcc', 'bccEmail', 'enableSsl']:
        if key in data:
            config['email'][key] = data[key]
    
    if Config.save_config(config):
        return jsonify({'code': 200, 'message': '保存成功'})
    else:
        return jsonify({'code': 500, 'message': '保存失败'})

# 图片配置接口
@bp.route('/image', methods=['GET'])
def get_image_config():
    """获取图片配置（从数据库读取）"""
    try:
        from app.models.birth_email_config import BirthEmailConfig
        # 直接从数据库读取当前季节的图片配置
        image_config = BirthEmailConfig.get_image_config()
        return jsonify({'code': 200, 'data': image_config})
    except Exception as e:
        import traceback
        print(f"获取图片配置失败: {e}\n{traceback.format_exc()}")
        # 如果数据库读取失败，返回默认配置
        config = Config.load_config()
        image_config = config.get('image', {})
        return jsonify({'code': 200, 'data': image_config})

@bp.route('/image', methods=['POST'])
def update_image_config():
    """更新图片配置"""
    data = request.json
    
    config = Config.load_config()
    
    if 'image' not in config:
        config['image'] = {}
    
    # 更新图片配置
    if 'backgroundImagePath' in data:
        config['image']['backgroundImagePath'] = data['backgroundImagePath']
    if 'mFont' in data:
        config['image']['mFont'] = data['mFont']
    if 'dateFont' in data:
        config['image']['dateFont'] = data['dateFont']
    
    # 更新姓名配置
    if 'name' in data:
        if 'name' not in config['image']:
            config['image']['name'] = {}
        for key in ['x', 'y', 'fontSize', 'fontColor', 'angle', 'positionConfig']:
            if key in data['name']:
                config['image']['name'][key] = data['name'][key]
    
    # 更新落款配置
    if 'signature' in data:
        if 'signature' not in config['image']:
            config['image']['signature'] = {}
        for key in ['x', 'y', 'text', 'fontSize', 'fontColor', 'angle']:
            if key in data['signature']:
                config['image']['signature'][key] = data['signature'][key]
    
    # 更新藏头诗配置
    if 'poem' in data:
        if 'poem' not in config['image']:
            config['image']['poem'] = {}
        for key in ['x', 'y', 'fontSize', 'fontColor', 'angle', 'bold', 'lineSpacing', 'font']:
            if key in data['poem']:
                config['image']['poem'][key] = data['poem'][key]
    
    # 使用数据库保存配置
    from app.models.birth_email_config import BirthEmailConfig
    try:
        # 构建完整的图片配置对象
        image_config = {
            'backgroundImagePath': data.get('backgroundImagePath', ''),
            'mFont': data.get('mFont', ''),
            'dateFont': data.get('dateFont', ''),
            'name': data.get('name', {}),
            'signature': data.get('signature', {}),
            'poem': data.get('poem', {})
        }
        BirthEmailConfig.update_image_config(image_config)
        return jsonify({'code': 200, 'message': '保存成功'})
    except Exception as e:
        import traceback
        return jsonify({'code': 500, 'message': f'保存失败: {str(e)}\n{traceback.format_exc()}'})

@bp.route('/no-synthesize-names', methods=['GET'])
def get_no_synthesize_names():
    """获取不合成名字列表"""
    try:
        from app.models.birth_email_config import BirthEmailConfig
        names = BirthEmailConfig.get_no_synthesize_names()
        return jsonify({'code': 200, 'data': names})
    except Exception as e:
        import traceback
        print(f"获取不合成名字列表失败: {e}\n{traceback.format_exc()}")
        return jsonify({'code': 500, 'message': '获取失败'})

@bp.route('/no-synthesize-names', methods=['POST'])
def update_no_synthesize_names():
    """更新不合成名字列表"""
    try:
        from app.models.birth_email_config import BirthEmailConfig
        data = request.json
        names_list = data.get('names', [])
        if BirthEmailConfig.set_no_synthesize_names(names_list):
            return jsonify({'code': 200, 'message': '保存成功'})
        else:
            return jsonify({'code': 500, 'message': '保存失败'})
    except Exception as e:
        import traceback
        print(f"更新不合成名字列表失败: {e}\n{traceback.format_exc()}")
        return jsonify({'code': 500, 'message': '保存失败'})

@bp.route('/scheduler/status', methods=['GET'])
def get_scheduler_status():
    """获取定时任务状态"""
    try:
        from app import app_scheduler
        from app.config import Config
        from datetime import datetime
        import pytz
        
        jobs = []
        for job in app_scheduler.get_jobs():
            next_run = job.next_run_time
            if next_run:
                # 转换为中国时区显示
                tz = pytz.timezone(Config.SCHEDULER_TIMEZONE)
                if next_run.tzinfo is None:
                    next_run = pytz.utc.localize(next_run)
                next_run_cst = next_run.astimezone(tz)
                next_run_str = next_run_cst.strftime('%Y-%m-%d %H:%M:%S %Z')
            else:
                next_run_str = '未计划'
            
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': next_run_str,
                'trigger': str(job.trigger)
            })
        
        # 从数据库读取定时任务时间
        birthday_check_time = Config.get_birthday_check_time()
        
        return jsonify({
            'code': 200,
            'data': {
                'running': app_scheduler.running,
                'jobs': jobs,
                'timezone': Config.SCHEDULER_TIMEZONE,
                'scheduled_time': birthday_check_time,
                'current_time': datetime.now(pytz.timezone(Config.SCHEDULER_TIMEZONE)).strftime('%Y-%m-%d %H:%M:%S %Z')
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取定时任务状态失败: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/scheduler/time', methods=['GET'])
def get_scheduler_time():
    """获取定时任务执行时间配置"""
    try:
        from app.models.birth_email_config import BirthEmailConfig
        time_str = BirthEmailConfig.get_birthday_check_time()
        return jsonify({
            'code': 200,
            'data': {
                'time': time_str
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取定时任务时间失败: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/scheduler/time', methods=['POST'])
def update_scheduler_time():
    """更新定时任务执行时间配置"""
    try:
        from app.models.birth_email_config import BirthEmailConfig
        from app import app_scheduler
        from app.config import Config
        from app.scheduler.birthday_job import send_birthday_emails
        import logging
        
        data = request.json
        time_str = data.get('time', '09:00')
        
        # 验证并保存时间
        if not BirthEmailConfig.set_birthday_check_time(time_str):
            return jsonify({
                'code': 400,
                'message': '时间格式不正确，请使用 HH:MM 格式（24小时制）'
            })
        
        # 重新配置定时任务
        if app_scheduler.running:
            # 移除旧任务
            try:
                app_scheduler.remove_job('birthday_email_job')
            except:
                pass
            
            # 添加新任务
            hour, minute = map(int, time_str.split(':'))
            app_scheduler.add_job(
                func=send_birthday_emails,
                trigger='cron',
                hour=hour,
                minute=minute,
                timezone=Config.SCHEDULER_TIMEZONE,
                id='birthday_email_job',
                name='生日邮件发送任务',
                replace_existing=True  # 如果任务已存在则替换
            )
            
            logger = logging.getLogger(__name__)
            logger.info(f"定时任务时间已更新为: {time_str}")
        
        return jsonify({
            'code': 200,
            'message': '定时任务时间更新成功'
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'更新定时任务时间失败: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/image/upload', methods=['POST'])
def upload_image():
    """上传背景图片"""
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '没有上传文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'code': 400, 'message': '文件名为空'})
    
    if not allowed_file(file.filename):
        return jsonify({'code': 400, 'message': '不支持的文件类型'})
    
    # 保存文件到assets/images目录
    backend_dir = Config.get_backend_dir()
    images_dir = os.path.join(backend_dir, Config.IMAGES_DIR)
    os.makedirs(images_dir, exist_ok=True)
    filename = secure_filename(file.filename)
    filepath = os.path.join(images_dir, filename)
    file.save(filepath)
    
    # 更新配置文件（使用相对路径）
    config = Config.load_config()
    if 'image' not in config:
        config['image'] = {}
    
    # 保存相对路径（相对于assets/images目录）
    config['image']['backgroundImagePath'] = filename
    
    # 如果还没有姓名配置，设置默认值
    if 'name' not in config['image']:
        config['image']['name'] = {'x': 100, 'y': 100, 'fontSize': 48, 'fontColor': '#000000', 'angle': 0}
    
    Config.save_config(config)
    
    return jsonify({
        'code': 200,
        'message': '上传成功',
        'data': {
            'image_path': filename  # 返回相对路径，前端会处理
        }
    })
