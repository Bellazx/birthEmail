from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
import os
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
# 配置单线程 executor，防止任务重复执行
executors = {
    'default': ThreadPoolExecutor(1)  # 只使用1个线程
}
app_scheduler = BackgroundScheduler(executors=executors)  # 使用app_scheduler避免与模块名冲突
_app_instance = None  # 保存应用实例，供定时任务使用
_job_registered = False  # 全局标志，防止重复注册定时任务

def create_app():
    app = Flask(__name__)
    
    # 配置Session密钥（用于登录验证）
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'birth-email-system-secret-key-2024')
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    
    # 配置CORS（支持credentials，用于session）
    CORS(app, resources={r"/birth-email/api/*": {"origins": "*", "supports_credentials": True}})
    
    # 配置静态文件路由（用于访问背景图片）
    from app.config import Config
    backend_dir = Config.get_backend_dir()
    assets_dir = os.path.join(backend_dir, Config.ASSETS_DIR)
    
    @app.route('/birth-email/api/static/images/<path:filename>')
    def serve_image(filename):
        """提供背景图片访问"""
        from flask import send_from_directory
        images_dir = os.path.join(assets_dir, 'images')
        return send_from_directory(images_dir, filename)
    
    # 数据库配置（用于系统表：email_config, image_config, email_log）
    # 从环境变量读取，如果没有则使用默认配置
    sql_server = os.getenv('SQL_SERVER', '10.119.2.152')
    sql_port = os.getenv('SQL_PORT', '1433')
    sql_database = os.getenv('SQL_DATABASE', 'staff')
    sql_username = os.getenv('SQL_USERNAME', 'staff')
    sql_password = os.getenv('SQL_PASSWORD', 'Hr9rlZ4y')
    
    # 使用ODBC Driver 17 for SQL Server
    database_uri = os.getenv(
        'DATABASE_URI',
        f'mssql+pyodbc://{sql_username}:{sql_password}@{sql_server}:{sql_port}/{sql_database}?driver=ODBC Driver 17 for SQL Server'
    )
    app.config['SQLALCHEMY_DATABASE_URI'] = database_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化扩展
    db.init_app(app)
    
    # 注册蓝图（添加 /birth-email 前缀）
    from app.api import config, preview, log, staff, auth
    app.register_blueprint(auth.bp, url_prefix='/birth-email/api/auth')
    app.register_blueprint(config.bp, url_prefix='/birth-email/api/config')
    app.register_blueprint(preview.bp, url_prefix='/birth-email/api/preview')
    app.register_blueprint(log.bp, url_prefix='/birth-email/api/logs')
    app.register_blueprint(staff.bp, url_prefix='/birth-email/api/staff')

    @app.cli.command('migrate-send-time-to-shanghai')
    def migrate_send_time_to_shanghai():
        """将 birth_email_log 表中已有的 send_time 从 UTC 转为上海时间并写回（一次性迁移）"""
        from app.models.email_log import EmailLog
        from app.config import Config
        updated = 0
        with app.app_context():
            for row in EmailLog.query.all():
                if row.send_time is None:
                    continue
                shanghai_time = Config.utc_naive_to_shanghai_naive(row.send_time)
                if shanghai_time is None:
                    continue
                row.send_time = shanghai_time
                updated += 1
            if updated > 0:
                db.session.commit()
                print(f"已将 {updated} 条记录的 send_time 从 UTC 转为上海时间并写回。")
            else:
                print("没有需要更新的记录（或所有 send_time 均为空）。")

    # 保存应用实例供定时任务使用
    global _app_instance
    _app_instance = app
    
    # 创建数据库表（必须在读取配置之前）
    # 使用try-except，允许数据库连接失败时应用仍能启动
    import logging
    logger = logging.getLogger(__name__)
    
    with app.app_context():
        try:
            from app.models.email_log import EmailLog
            from app.models.birth_email_config import BirthEmailConfig
            from app.models.employee_poem import EmployeePoem
            db.create_all()
            logger.info("数据库表创建成功")
        except Exception as e:
            logger.warning(f"数据库连接失败，应用将继续运行但部分功能可能不可用: {str(e)}")
            logger.warning("请确保ODBC Driver已正确安装")
    
    # 启动定时任务（在数据库表创建之后）
    # 注意：Flask debug模式会使用reloader，导致应用被加载两次（主进程和子进程）
    # 只在子进程中启动定时任务（WERKZEUG_RUN_MAIN='true'），避免重复注册
    import logging
    global _job_registered
    logger = logging.getLogger(__name__)
    
    # 在reloader模式下，只有子进程（WERKZEUG_RUN_MAIN='true'）才应该启动定时任务
    # 如果没有设置WERKZEUG_RUN_MAIN（非debug模式），也启动定时任务
    werkzeug_run_main = os.environ.get('WERKZEUG_RUN_MAIN')
    is_reloader_child = werkzeug_run_main == 'true'
    is_non_debug = werkzeug_run_main is None
    
    logger.info(f"WERKZEUG_RUN_MAIN={werkzeug_run_main}, is_reloader_child={is_reloader_child}, is_non_debug={is_non_debug}, scheduler_running={app_scheduler.running}, _job_registered={_job_registered}")
    
    # 如果任务已经注册过（全局标志），直接返回
    if _job_registered:
        logger.info("定时任务已注册（全局标志），跳过重复注册")
        return
    
    # 只在子进程或非debug模式下启动定时任务
    if not (is_reloader_child or is_non_debug):
        logger.info("当前为主进程（reloader模式），跳过定时任务注册")
        return
    
    # 如果scheduler已经在运行，检查是否已有任务
    if app_scheduler.running:
        existing_jobs = app_scheduler.get_jobs()
        birthday_job_exists = any(job.id == 'birthday_email_job' for job in existing_jobs)
        
        if birthday_job_exists:
            logger.info(f"定时任务已存在（scheduler检查），跳过注册。当前任务数: {len(existing_jobs)}")
            for job in existing_jobs:
                logger.info(f"  已存在任务: ID={job.id}, 名称={job.name}, 下次执行={job.next_run_time}")
            _job_registered = True  # 标记为已注册
            return  # 如果任务已存在，直接返回，不继续执行
    
    # 启动scheduler并注册任务
    if not app_scheduler.running:
        app_scheduler.start()
        from app.scheduler.birthday_job import send_birthday_emails
        from app.config import Config
        
        # 从数据库读取定时任务时间（需要在应用上下文中）
        with app.app_context():
            try:
                birthday_check_time = Config.get_birthday_check_time()
                logger.info(f"从数据库读取定时任务时间: {birthday_check_time}")
            except Exception as e:
                logger.error(f"从数据库读取定时任务时间失败: {e}，使用默认值 06:00")
                birthday_check_time = '06:00'
        
        # 使用app_scheduler避免与app.scheduler模块名冲突
        # 先检查任务是否已存在，如果存在则先移除（避免重复注册）
        try:
            app_scheduler.remove_job('birthday_email_job')
            logger.info("移除已存在的定时任务，准备重新注册")
        except:
            pass  # 任务不存在，继续注册
        
        hour, minute = map(int, birthday_check_time.split(':'))
        
        # 再次检查任务是否已存在（双重检查）
        try:
            existing_job = app_scheduler.get_job('birthday_email_job')
            if existing_job:
                logger.warning(f"任务已存在，移除后重新注册: {existing_job}")
                app_scheduler.remove_job('birthday_email_job')
        except:
            pass
        
        # 在注册前最后一次检查（三重检查）
        final_check = app_scheduler.get_job('birthday_email_job')
        if final_check:
            logger.warning(f"任务在注册前已存在，跳过注册: {final_check}")
            _job_registered = True
            return
        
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
        
        # 验证任务是否真的只注册了一次
        all_jobs = app_scheduler.get_jobs()
        birthday_jobs = [job for job in all_jobs if job.id == 'birthday_email_job']
        if len(birthday_jobs) > 1:
            logger.error(f"错误：任务被注册了 {len(birthday_jobs)} 次！正在清理...")
            # 保留第一个，移除其他的
            for job in birthday_jobs[1:]:
                try:
                    app_scheduler.remove_job(job.id)
                    logger.info(f"已移除重复任务: {job.id}")
                except:
                    pass
        
        # 标记为已注册
        _job_registered = True
        
        logger.info(f"定时任务已启动，每天 {birthday_check_time} 执行，时区: {Config.SCHEDULER_TIMEZONE}")
        # 打印定时任务详细信息
        jobs = app_scheduler.get_jobs()
        logger.info(f"当前已注册的定时任务数量: {len(jobs)}")
        for job in jobs:
            logger.info(f"  任务ID: {job.id}, 名称: {job.name}, 下次执行: {job.next_run_time}")
        
        # 检查是否有重复的任务
        birthday_jobs = [job for job in jobs if job.id == 'birthday_email_job']
        if len(birthday_jobs) > 1:
            logger.error(f"警告：发现 {len(birthday_jobs)} 个重复的定时任务，正在清理...")
            # 保留第一个，移除其他的
            for job in birthday_jobs[1:]:
                try:
                    app_scheduler.remove_job(job.id)
                    logger.info(f"已移除重复任务: {job.id}")
                except:
                    pass
    else:
        import logging
        logger = logging.getLogger(__name__)
        if os.environ.get('WERKZEUG_RUN_MAIN') is None:
            logger.info("检测到Flask reloader主进程，跳过定时任务注册（避免重复）")
    
    return app

