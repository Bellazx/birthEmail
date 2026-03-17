import os
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

class Config:
    # SQL Server连接配置
    SQL_SERVER = os.getenv('SQL_SERVER', '10.119.2.152')
    SQL_PORT = os.getenv('SQL_PORT', '1433')
    SQL_DATABASE = os.getenv('SQL_DATABASE', 'staff')
    SQL_USERNAME = os.getenv('SQL_USERNAME', 'staff')
    SQL_PASSWORD = os.getenv('SQL_PASSWORD', 'Hr9rlZ4y')
    
    # 资源文件目录（字体、图片等静态资源）
    ASSETS_DIR = os.getenv('ASSETS_DIR', 'assets')
    FONTS_DIR = os.path.join(ASSETS_DIR, 'fonts')  # 字体文件目录
    IMAGES_DIR = os.path.join(ASSETS_DIR, 'images')  # 背景图片目录
    
    # 文件上传配置
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads/images')
    MAX_UPLOAD_SIZE = 20 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    
    # 生成的图片保存路径
    GENERATED_IMAGES_FOLDER = os.getenv('GENERATED_IMAGES_FOLDER', 'uploads/generated')
    
    @staticmethod
    def get_backend_dir():
        """获取backend目录的绝对路径"""
        # 从app/config.py的位置向上两级到backend目录
        current_file = os.path.abspath(__file__)
        return os.path.dirname(os.path.dirname(current_file))
    
    @staticmethod
    def get_assets_path(relative_path):
        """
        获取资源文件的绝对路径
        如果是相对路径，则相对于backend/assets目录
        """
        backend_dir = Config.get_backend_dir()
        if os.path.isabs(relative_path):
            return relative_path
        else:
            return os.path.join(backend_dir, Config.ASSETS_DIR, relative_path)
    
    @staticmethod
    def get_fonts_path(relative_path):
        """获取字体文件的绝对路径"""
        backend_dir = Config.get_backend_dir()
        if os.path.isabs(relative_path):
            return relative_path
        else:
            return os.path.join(backend_dir, Config.FONTS_DIR, relative_path)
    
    @staticmethod
    def get_images_path(relative_path):
        """获取图片文件的绝对路径"""
        backend_dir = Config.get_backend_dir()
        if os.path.isabs(relative_path):
            return relative_path
        else:
            return os.path.join(backend_dir, Config.IMAGES_DIR, relative_path)
    
    # 定时任务配置（展示与定时任务均使用该时区）
    SCHEDULER_TIMEZONE = 'Asia/Shanghai'
    DISPLAY_TIMEZONE = 'Asia/Shanghai'

    @staticmethod
    def now_shanghai():
        """返回当前上海时间（naive），用于统一存储到数据库"""
        import pytz
        tz = pytz.timezone(Config.SCHEDULER_TIMEZONE)
        return datetime.now(tz).replace(tzinfo=None)

    @staticmethod
    def utc_naive_to_shanghai_naive(dt):
        """
        将 naive 的 UTC 时间转为 naive 的上海时间。
        用于数据迁移：库里旧数据按 UTC 解读后转成上海时间写回。
        """
        if dt is None or not isinstance(dt, datetime):
            return None
        import pytz
        utc = pytz.UTC
        shanghai = pytz.timezone(Config.SCHEDULER_TIMEZONE)
        if dt.tzinfo is None:
            dt = utc.localize(dt)
        return dt.astimezone(shanghai).replace(tzinfo=None)

    @staticmethod
    def get_birthday_check_time():
        """从数据库获取定时任务执行时间"""
        try:
            from app.models.birth_email_config import BirthEmailConfig
            return BirthEmailConfig.get_birthday_check_time()
        except Exception as e:
            # 如果数据库读取失败，使用环境变量或默认值
            return os.getenv('BIRTHDAY_CHECK_TIME', '09:00')
    
    # 配置文件路径（已废弃，改为从数据库读取）
    # CONFIG_FILE = os.getenv('CONFIG_FILE', 'config.json')
    
    @staticmethod
    def load_config():
        """
        从数据库加载配置（兼容旧接口）
        返回格式与原来的 config.json 相同
        """
        from app.models.birth_email_config import BirthEmailConfig
        # 直接从数据库读取配置，如果失败则抛出异常
        # 因为系统依赖数据库配置，不应该使用硬编码的默认值
        email_config = BirthEmailConfig.get_email_config()
        image_config = BirthEmailConfig.get_image_config()
        
        return {
            'email': email_config,
            'image': image_config
        }
    
    @staticmethod
    def save_config(config_data):
        """
        保存配置到数据库（兼容旧接口）
        注意：此方法主要用于兼容旧代码，新代码应该直接使用 BirthEmailConfig 的方法
        """
        try:
            from app.models.birth_email_config import BirthEmailConfig
            # 更新邮件配置
            if 'email' in config_data:
                BirthEmailConfig.update_email_config(config_data['email'])
            # 更新图片配置（使用当前季节）
            if 'image' in config_data:
                BirthEmailConfig.update_image_config(config_data['image'])
            return True
        except Exception as e:
            print(f"保存配置到数据库失败: {e}")
            return False
    
    # get_default_config() 方法已删除
    # 现在所有配置都从数据库读取，不再使用硬编码的默认值
    # 如果数据库连接失败，系统会抛出异常，确保配置的正确性

