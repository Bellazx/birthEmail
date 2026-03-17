from app import db
from datetime import datetime
import json

class BirthEmailConfig(db.Model):
    """统一配置表（birth_email_config）"""
    __tablename__ = 'birth_email_config'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    config_key = db.Column(db.String(200), unique=True, nullable=False, comment='配置键名（唯一）')
    config_value = db.Column(db.Text, comment='配置值')
    config_type = db.Column(db.String(50), default='string', comment='配置类型：string/int/bool/json')
    config_category = db.Column(db.String(50), default='general', comment='配置分类：email/system/image')
    description = db.Column(db.String(500), comment='配置说明')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'config_key': self.config_key,
            'config_value': self.config_value,
            'config_type': self.config_type,
            'config_category': self.config_category,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def get_value(key, default=None):
        """根据key获取配置值，并进行类型转换"""
        config = BirthEmailConfig.query.filter_by(config_key=key).first()
        if config:
            if config.config_type == 'int':
                try:
                    return int(config.config_value)
                except:
                    return default
            elif config.config_type == 'bool':
                return config.config_value.lower() in ('true', '1', 'yes')
            elif config.config_type == 'json':
                try:
                    return json.loads(config.config_value)
                except:
                    return default
            return config.config_value
        return default
    
    @staticmethod
    def set_value(key, value, config_type='string', config_category='general', description=''):
        """设置配置值"""
        config = BirthEmailConfig.query.filter_by(config_key=key).first()
        if config:
            config.config_value = str(value) if config_type != 'json' else json.dumps(value, ensure_ascii=False)
            config.config_type = config_type
            config.config_category = config_category
            if description:
                config.description = description
            config.updated_at = datetime.now()
        else:
            config = BirthEmailConfig(
                config_key=key,
                config_value=str(value) if config_type != 'json' else json.dumps(value, ensure_ascii=False),
                config_type=config_type,
                config_category=config_category,
                description=description
            )
            db.session.add(config)
        db.session.commit()
        return True
    
    @staticmethod
    def get_email_config():
        """获取所有邮件配置，返回字典格式"""
        configs = BirthEmailConfig.query.filter_by(config_category='email').all()
        result = {}
        for config in configs:
            key = config.config_key.replace('email.', '')
            result[key] = BirthEmailConfig.get_value(config.config_key)
        return result
    
    @staticmethod
    def get_image_config(season=None):
        """
        获取图片配置，返回字典格式
        如果season为None，则根据当前月份自动判断季节
        """
        from datetime import datetime
        if season is None:
            month = datetime.now().month
            if month in [3, 4, 5]:
                season = 'spring'
            elif month in [6, 7, 8]:
                season = 'summer'
            elif month in [9, 10, 11]:
                season = 'autumn'
            else:
                season = 'winter'
        
        # 查询该季节的所有配置
        prefix = f'image.{season}.'
        configs = BirthEmailConfig.query.filter(
            BirthEmailConfig.config_key.like(f'{prefix}%')
        ).all()
        
        # 初始化结果，使用数据库初始化脚本中的默认值（如果查询不到配置，这些值会被使用）
        # 注意：这些默认值应该与数据库初始化脚本中的值保持一致
        result = {
            'backgroundImagePath': '',
            'mFont': 'fonts/FZXSLKJT.TTF',
            'dateFont': 'fonts/FZCSJW.TTF',
            'name': {
                'x': 200,  # 与数据库初始化脚本中的默认值保持一致
                'y': 100,  # 与数据库初始化脚本中的默认值保持一致
                'fontSize': 85,  # 与数据库初始化脚本中的默认值保持一致
                'fontColor': '#000000',
                'angle': 0,
                'positionConfig': {}
            },
            'signature': {
                'x': 1046,
                'y': 2875,
                'text': '',
                'fontSize': 56,
                'fontColor': '#8e693a',
                'angle': 0,
                'positionConfig': {'default': {'x': 1046, 'y': 2875, 'text': ''}}  # 签名位置配置（JSON格式，包含x、y坐标和text文本）
            },
            'poem': {  # 藏头诗配置
                'x': 200,  # X坐标
                'y': 400,  # Y坐标（第一行）
                'fontSize': 32,  # 字体大小
                'fontColor': '#000000',  # 字体颜色
                'angle': 0,  # 旋转角度
                'bold': False,  # 是否加粗
                'lineSpacing': 1.5,  # 行间距倍数
                'font': 'fonts/FZCSJW.TTF'  # 字体路径（默认使用日期字体）
            }
        }
        
        # 从数据库读取配置值，如果数据库中有值则使用数据库的值，否则使用上面的默认值
        for config in configs:
            key = config.config_key.replace(prefix, '')
            value = BirthEmailConfig.get_value(config.config_key)
            
            # 如果数据库中的值为None或空字符串，跳过（使用默认值）
            if value is None:
                continue
                
            if key == 'background_image_path':
                result['backgroundImagePath'] = str(value) if value else ''
            elif key == 'm_font':
                result['mFont'] = str(value) if value else 'fonts/FZXSLKJT.TTF'
            elif key == 'date_font':
                result['dateFont'] = str(value) if value else 'fonts/FZCSJW.TTF'
            elif key == 'name_x':
                result['name']['x'] = int(value) if value is not None else result['name']['x']
            elif key == 'name_y':
                result['name']['y'] = int(value) if value is not None else result['name']['y']
            elif key == 'name_font_size':
                result['name']['fontSize'] = int(value) if value is not None else 85
            elif key == 'name_font_color':
                result['name']['fontColor'] = str(value) if value else '#000000'
            elif key == 'name_angle':
                result['name']['angle'] = int(value) if value is not None else 0
            elif key == 'name_position_config':
                result['name']['positionConfig'] = value if value else {}
            elif key == 'signature_position_config':
                result['signature']['positionConfig'] = value if value else {}
                # 从positionConfig中读取x、y、text（兼容旧代码）
                if result['signature']['positionConfig'] and isinstance(result['signature']['positionConfig'], dict):
                    default_pos = result['signature']['positionConfig'].get('default', {})
                    if isinstance(default_pos, dict):
                        result['signature']['x'] = default_pos.get('x', 1046)
                        result['signature']['y'] = default_pos.get('y', 2875)
                        result['signature']['text'] = default_pos.get('text', '')
            elif key == 'signature_font_size':
                result['signature']['fontSize'] = int(value) if value is not None else 56
            elif key == 'signature_font_color':
                result['signature']['fontColor'] = str(value) if value else '#8e693a'
            elif key == 'signature_angle':
                result['signature']['angle'] = int(value) if value is not None else 0
            elif key == 'signature_position_config':
                result['signature']['positionConfig'] = value if value else {}
            elif key == 'poem_x':
                result['poem']['x'] = int(value) if value is not None else result['poem']['x']
            elif key == 'poem_y':
                result['poem']['y'] = int(value) if value is not None else result['poem']['y']
            elif key == 'poem_font_size':
                result['poem']['fontSize'] = int(value) if value is not None else result['poem']['fontSize']
            elif key == 'poem_font_color':
                result['poem']['fontColor'] = str(value) if value else result['poem']['fontColor']
            elif key == 'poem_angle':
                result['poem']['angle'] = int(value) if value is not None else result['poem']['angle']
            elif key == 'poem_bold':
                result['poem']['bold'] = bool(value) if value is not None else result['poem']['bold']
            elif key == 'poem_line_spacing':
                result['poem']['lineSpacing'] = float(value) if value is not None else result['poem']['lineSpacing']
            elif key == 'poem_font':
                result['poem']['font'] = str(value) if value else result['poem']['font']
        
        # 调试信息：打印读取到的配置数量
        print(f"从数据库读取图片配置（季节: {season}），找到 {len(configs)} 条配置")
        
        return result
    
    @staticmethod
    def update_email_config(email_config):
        """更新邮件配置"""
        key_mapping = {
            'emailAdr': 'email.emailAdr',
            'emailPwd': 'email.emailPwd',
            'emailPort': 'email.emailPort',
            'smtpHost': 'email.smtpHost',
            'emailSubject': 'email.emailSubject',
            'emailContent': 'email.emailContent',
            'senderName': 'email.senderName',
            'needBcc': 'email.needBcc',
            'bccEmail': 'email.bccEmail',
            'enableSsl': 'email.enableSsl'
        }
        
        type_mapping = {
            'emailPort': 'int',
            'enableSsl': 'bool'
        }
        
        for key, value in email_config.items():
            if key in key_mapping:
                config_key = key_mapping[key]
                config_type = type_mapping.get(key, 'string')
                BirthEmailConfig.set_value(config_key, value, config_type, 'email')
        return True
    
    @staticmethod
    def update_image_config(image_config, season=None):
        """更新图片配置"""
        from datetime import datetime
        if season is None:
            month = datetime.now().month
            if month in [3, 4, 5]:
                season = 'spring'
            elif month in [6, 7, 8]:
                season = 'summer'
            elif month in [9, 10, 11]:
                season = 'autumn'
            else:
                season = 'winter'
        
        prefix = f'image.{season}.'
        
        # 更新基础配置
        if 'backgroundImagePath' in image_config:
            BirthEmailConfig.set_value(f'{prefix}background_image_path', image_config['backgroundImagePath'], 'string', 'image')
        if 'mFont' in image_config:
            BirthEmailConfig.set_value(f'{prefix}m_font', image_config['mFont'], 'string', 'image')
        if 'dateFont' in image_config:
            BirthEmailConfig.set_value(f'{prefix}date_font', image_config['dateFont'], 'string', 'image')
        
        # 更新姓名配置
        if 'name' in image_config:
            name_config = image_config['name']
            if 'x' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_x', name_config['x'], 'int', 'image')
            if 'y' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_y', name_config['y'], 'int', 'image')
            if 'fontSize' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_font_size', name_config['fontSize'], 'int', 'image')
            if 'fontColor' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_font_color', name_config['fontColor'], 'string', 'image')
            if 'angle' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_angle', name_config['angle'], 'int', 'image')
            if 'positionConfig' in name_config:
                BirthEmailConfig.set_value(f'{prefix}name_position_config', name_config['positionConfig'], 'json', 'image')
        
        # 更新落款配置
        if 'signature' in image_config:
            signature_config = image_config['signature']
            # 如果提供了positionConfig，直接保存
            if 'positionConfig' in signature_config:
                BirthEmailConfig.set_value(f'{prefix}signature_position_config', signature_config['positionConfig'], 'json', 'image')
            # 兼容旧代码：如果提供了x、y、text但没有positionConfig，则构建positionConfig
            elif 'x' in signature_config or 'y' in signature_config or 'text' in signature_config:
                position_config = {'default': {}}
                if 'x' in signature_config:
                    position_config['default']['x'] = signature_config['x']
                if 'y' in signature_config:
                    position_config['default']['y'] = signature_config['y']
                if 'text' in signature_config:
                    position_config['default']['text'] = signature_config['text']
                BirthEmailConfig.set_value(f'{prefix}signature_position_config', position_config, 'json', 'image')
            if 'fontSize' in signature_config:
                BirthEmailConfig.set_value(f'{prefix}signature_font_size', signature_config['fontSize'], 'int', 'image')
            if 'fontColor' in signature_config:
                BirthEmailConfig.set_value(f'{prefix}signature_font_color', signature_config['fontColor'], 'string', 'image')
            if 'angle' in signature_config:
                BirthEmailConfig.set_value(f'{prefix}signature_angle', signature_config['angle'], 'int', 'image')
        
        # 更新藏头诗配置
        if 'poem' in image_config:
            poem_config = image_config['poem']
            if 'x' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_x', poem_config['x'], 'int', 'image')
            if 'y' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_y', poem_config['y'], 'int', 'image')
            if 'fontSize' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_font_size', poem_config['fontSize'], 'int', 'image')
            if 'fontColor' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_font_color', poem_config['fontColor'], 'string', 'image')
            if 'angle' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_angle', poem_config['angle'], 'int', 'image')
            if 'bold' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_bold', poem_config['bold'], 'bool', 'image')
            if 'lineSpacing' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_line_spacing', poem_config['lineSpacing'], 'string', 'image')
            if 'font' in poem_config:
                BirthEmailConfig.set_value(f'{prefix}poem_font', poem_config['font'], 'string', 'image')
        
        return True
    
    @staticmethod
    def get_system_config():
        """获取所有系统配置（如登录账号密码），返回字典格式"""
        configs = BirthEmailConfig.query.filter_by(config_category='system').all()
        result = {}
        for config in configs:
            key = config.config_key.replace('system.', '')
            result[key] = BirthEmailConfig.get_value(config.config_key)
        return result
    
    @staticmethod
    def get_no_synthesize_names():
        """获取不合成名字列表（返回列表格式）"""
        names = BirthEmailConfig.get_value('system.no_synthesize_names', [])
        if isinstance(names, list):
            return names
        elif isinstance(names, str):
            try:
                return json.loads(names)
            except:
                return []
        return []
    
    @staticmethod
    def set_no_synthesize_names(names_list):
        """设置不合成名字列表（接受列表格式）"""
        if not isinstance(names_list, list):
            names_list = []
        # 确保所有元素都是字符串
        names_list = [str(name).strip() for name in names_list if name]
        BirthEmailConfig.set_value('system.no_synthesize_names', names_list, 'json', 'system', '不合成名字列表（JSON数组格式）')
        return True
    
    @staticmethod
    def get_employee_poem(employee_name):
        """获取员工的藏头诗（返回字符串，多行用换行符分隔）"""
        poem = BirthEmailConfig.get_value(f'system.employee_poem.{employee_name}', '')
        return str(poem).strip() if poem else ''
    
    @staticmethod
    def set_employee_poem(employee_name, poem_text):
        """设置员工的藏头诗（接受多行文本，用换行符分隔）"""
        if not employee_name or not str(employee_name).strip():
            return False
        poem_text = str(poem_text).strip() if poem_text else ''
        BirthEmailConfig.set_value(
            f'system.employee_poem.{employee_name}',
            poem_text,
            'string',
            'system',
            f'员工 {employee_name} 的藏头诗（多行文本，用换行符分隔）'
        )
        return True
    
    @staticmethod
    def get_all_employee_poems():
        """获取所有员工的藏头诗配置（返回字典：{员工姓名: 藏头诗内容}）"""
        configs = BirthEmailConfig.query.filter(
            BirthEmailConfig.config_key.like('system.employee_poem.%')
        ).all()
        result = {}
        for config in configs:
            # 从 config_key 中提取员工姓名
            # system.employee_poem.张三 -> 张三
            employee_name = config.config_key.replace('system.employee_poem.', '')
            result[employee_name] = config.config_value if config.config_value else ''
        return result
    
    @staticmethod
    def get_birthday_check_time():
        """获取定时任务执行时间（格式：HH:MM）"""
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            time_str = BirthEmailConfig.get_value('system.birthday_check_time', '09:00')
            logger.info(f"从数据库读取的原始时间值: '{time_str}' (类型: {type(time_str)})")
            
            # 验证时间格式
            try:
                hour, minute = map(int, time_str.split(':'))
                if 0 <= hour <= 23 and 0 <= minute <= 59:
                    formatted_time = f"{hour:02d}:{minute:02d}"
                    logger.info(f"格式化后的时间: {formatted_time}")
                    return formatted_time
                else:
                    logger.warning(f"时间值超出范围: hour={hour}, minute={minute}")
            except Exception as e:
                logger.error(f"解析时间格式失败: {e}, 原始值: '{time_str}'")
            
            # 如果格式不正确，返回默认值
            logger.warning(f"使用默认时间值: 09:00")
            return '09:00'
        except Exception as e:
            # 数据库连接失败或其他异常，记录详细错误信息
            logger.error(f"从数据库读取定时任务时间失败: {e}，使用默认值 09:00")
            logger.warning(f"使用默认时间值: 09:00")
            return '09:00'
    
    @staticmethod
    def set_birthday_check_time(time_str):
        """设置定时任务执行时间（格式：HH:MM）"""
        # 验证时间格式
        try:
            hour, minute = map(int, time_str.split(':'))
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                formatted_time = f"{hour:02d}:{minute:02d}"
                BirthEmailConfig.set_value('system.birthday_check_time', formatted_time, 'string', 'system', '定时任务执行时间（格式：HH:MM，24小时制）')
                return True
        except:
            pass
        return False

