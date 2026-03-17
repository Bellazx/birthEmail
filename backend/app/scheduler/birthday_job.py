from datetime import datetime, date, time as dt_time
import pytz
from app.services.birthday_service import BirthdayService
from app.services.image_service import ImageService
from app.services.email_service import EmailService
from app.models.email_log import EmailLog
from app import db
from app.config import Config
from flask import current_app
import logging
import threading
import os

# 根据操作系统导入文件锁模块
if os.name == 'nt':  # Windows
    import msvcrt
    fcntl = None
else:  # Linux/Unix
    import fcntl
    msvcrt = None

logger = logging.getLogger(__name__)

# 用于防止重复执行的锁
_execution_lock = threading.Lock()
_last_execution_date = None
_execution_file_lock_path = None

def _get_lock_file_path():
    """获取锁文件路径"""
    global _execution_file_lock_path
    if _execution_file_lock_path is None:
        import tempfile
        lock_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logs')
        os.makedirs(lock_dir, exist_ok=True)
        _execution_file_lock_path = os.path.join(lock_dir, 'birthday_job.lock')
    return _execution_file_lock_path

def _acquire_file_lock():
    """尝试获取文件锁（跨进程）"""
    lock_file_path = _get_lock_file_path()
    try:
        if os.name == 'nt':  # Windows
            if msvcrt is None:
                logger.warning("Windows系统但msvcrt模块不可用，跳过文件锁")
                return None
            lock_file = open(lock_file_path, 'w')
            try:
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                return lock_file
            except IOError:
                lock_file.close()
                return None
        else:  # Linux/Unix
            if fcntl is None:
                logger.warning("Linux/Unix系统但fcntl模块不可用，跳过文件锁")
                return None
            lock_file = open(lock_file_path, 'w')
            try:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                return lock_file
            except IOError:
                lock_file.close()
                return None
    except Exception as e:
        logger.error(f"获取文件锁失败: {e}")
        return None

def send_birthday_emails():
    """定时任务：发送生日祝福邮件"""
    global _last_execution_date
    
    # 使用文件锁防止跨进程重复执行
    lock_file = _acquire_file_lock()
    if lock_file is None:
        logger.warning("无法获取文件锁，可能有其他进程正在执行，跳过本次执行")
        return
    
    try:
        # 使用线程锁防止同一进程内并发执行
        if not _execution_lock.acquire(blocking=False):
            logger.warning("定时任务正在执行中（线程锁），跳过本次执行")
            return
        
        try:
            # 需要应用上下文才能使用数据库
            from app import _app_instance
            
            if _app_instance is None:
                logger.error("应用实例未初始化，无法执行定时任务")
                return
            
            # 检查“今天”是否已执行：按上海时间日历日判断，send_time 存的是上海时间
            tz = pytz.timezone(Config.SCHEDULER_TIMEZONE)
            now_tz = datetime.now(tz)
            today = now_tz.date()
            today_start = datetime.combine(today, dt_time.min)
            today_end = datetime.combine(today, dt_time(23, 59, 59, 999999))
            with _app_instance.app_context():
                all_today_logs = EmailLog.query.filter(
                    EmailLog.send_time >= today_start,
                    EmailLog.send_time <= today_end
                ).count()
                success_today_logs = EmailLog.query.filter(
                    EmailLog.send_time >= today_start,
                    EmailLog.send_time <= today_end,
                    EmailLog.status == 'success'
                ).count()
                
                # 如果今天已经有成功记录，说明已经执行过了
                if success_today_logs > 0:
                    logger.warning(f"今天（{today}）的定时任务已经执行过（已有 {success_today_logs} 条成功记录，共 {all_today_logs} 条记录），跳过本次执行")
                    return
                
                try:
                    logger.info("=" * 50)
                    logger.info(f"开始执行生日邮件发送任务... (执行时间: {datetime.now()})")
                    
                    # 标记今天已执行（内存变量，作为额外保护）
                    _last_execution_date = today
                    
                    # 获取今天过生日的员工
                    staff_list = BirthdayService.get_today_birthday_staff()
                    
                    if not staff_list:
                        logger.info("今天没有员工过生日")
                        return
                    
                    logger.info(f"找到 {len(staff_list)} 位今天过生日的员工")
                    
                    # 为每个员工发送邮件
                    for staff in staff_list:
                        try:
                            # 生成生日图片（方法内部会自动从数据库读取不合成名字列表）
                            image_path = ImageService.generate_birthday_image(
                                staff['name']
                            )
                            
                            # 发送邮件
                            success, error_msg = EmailService.send_birthday_email(
                                staff['name'],
                                staff['email'],
                                image_path
                            )
                            
                            # 记录日志（send_time 按上海时间存储）
                            log = EmailLog(
                                staff_id=staff['id'],
                                staff_name=staff['name'],
                                staff_email=staff['email'],
                                birthday_date=staff['birth'],
                                status='success' if success else 'failed',
                                error_message=error_msg,
                                image_path=image_path if success else None,
                                send_time=Config.now_shanghai()
                            )
                            db.session.add(log)
                            db.session.commit()
                            
                            if success:
                                logger.info(f"成功发送邮件给: {staff['name']} ({staff['email']})")
                            else:
                                logger.error(f"发送邮件失败: {staff['name']} - {error_msg}")
                                
                        except Exception as e:
                            # 记录错误日志
                            import traceback
                            error_detail = f"{str(e)}\n{traceback.format_exc()}"
                            logger.error(f"处理员工 {staff.get('name')} 时发生错误: {error_detail}")
                            
                            try:
                                log = EmailLog(
                                    staff_id=staff.get('id'),
                                    staff_name=staff.get('name'),
                                    staff_email=staff.get('email'),
                                    birthday_date=staff.get('birth'),
                                    status='failed',
                                    error_message=str(e),
                                    image_path=None,
                                    send_time=Config.now_shanghai()
                                )
                                db.session.add(log)
                                db.session.commit()
                            except Exception as log_error:
                                logger.error(f"记录错误日志失败: {str(log_error)}")
                    
                    logger.info("生日邮件发送任务完成")
                    logger.info("=" * 50)
                except Exception as e:
                    import traceback
                    error_detail = f"{str(e)}\n{traceback.format_exc()}"
                    logger.error(f"定时任务执行失败: {error_detail}")
                    # 如果执行失败，重置执行日期，允许重试
                    _last_execution_date = None
        finally:
            # 释放线程锁
            if _execution_lock.locked():
                _execution_lock.release()
    finally:
        # 释放文件锁
        if lock_file:
            try:
                if os.name == 'nt':  # Windows
                    if msvcrt:
                        msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                else:  # Linux/Unix
                    if fcntl:
                        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
                lock_file.close()
            except:
                pass

def init_scheduler(sched):
    """初始化定时任务（已废弃，现在直接在__init__.py中初始化）"""
    pass

