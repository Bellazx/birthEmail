from flask import Blueprint, request, jsonify
from app.services.birthday_service import BirthdayService
from app.services.image_service import ImageService
from app.services.email_service import EmailService
from app.services.poem_service import PoemService
from app.models.email_log import EmailLog
from app.models.birth_email_config import BirthEmailConfig
from app.models.employee_poem import EmployeePoem
from app import db
import pyodbc
from app.config import Config
from datetime import date, datetime
import pytz
import threading
from concurrent.futures import ThreadPoolExecutor

bp = Blueprint('staff', __name__)

# 创建线程池用于藏头诗重新生成任务（最多5个并发线程）
# ThreadPoolExecutor会自动管理线程的生命周期，任务完成后线程会被回收
_poem_regenerate_executor = ThreadPoolExecutor(max_workers=5, thread_name_prefix='poem_regenerate')

@bp.route('', methods=['GET'])
def get_staff_list():
    """获取员工列表"""
    try:
        # 连接SQL Server
        conn_str = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
            f"DATABASE={Config.SQL_DATABASE};"
            f"UID={Config.SQL_USERNAME};"
            f"PWD={Config.SQL_PASSWORD}"
        )
        
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        # 查询所有在职员工
        query = """
            SELECT id, name, email, birth, gender, depart
            FROM staff
            WHERE email IS NOT NULL AND email != '' 
              AND birth IS NOT NULL AND birth != ''
              AND status = '在职'
            ORDER BY id
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # 获取所有员工的藏头诗（用于前端展示）
        all_poems = EmployeePoem.get_all_poems_dict()
        
        staff_list = []
        # 使用中国时区获取当天日期
        tz_shanghai = pytz.timezone('Asia/Shanghai')
        today = datetime.now(tz_shanghai).date()
        target_month = today.month
        target_day = today.day
        
        for row in rows:
            birth_str = row[3] if row[3] else ''
            birth_date = BirthdayService.parse_birth_date(birth_str)
            is_today_birthday = False
            
            if birth_date and birth_date[0] == target_month and birth_date[1] == target_day:
                is_today_birthday = True
            
            staff_id = row[0]
            poem_info = all_poems.get(staff_id, {})
            
            staff_list.append({
                'id': staff_id,
                'name': row[1] if row[1] else '',
                'email': row[2] if row[2] else '',
                'birth': birth_str,
                'gender': row[4] if row[4] else '',
                'depart': row[5] if row[5] else '',
                'is_today_birthday': is_today_birthday,
                'poem': poem_info.get('poem_text', '') if poem_info else '',
                'poem_status': poem_info.get('status', '') if poem_info else ''
            })
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': staff_list,
                'total': len(staff_list)
            }
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'查询员工列表失败: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/today-birthday', methods=['GET'])
def get_today_birthday_staff():
    """获取今天过生日的员工"""
    try:
        staff_list = BirthdayService.get_today_birthday_staff()
        return jsonify({
            'code': 200,
            'data': {
                'list': staff_list,
                'total': len(staff_list)
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'查询失败: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/send-email', methods=['POST'])
def send_email_manually():
    """手动发送生日祝福邮件"""
    data = request.json
    staff_id = data.get('staff_id')
    staff_name = data.get('staff_name')
    staff_email = data.get('staff_email')
    staff_birth = data.get('birth', '')
    
    if not staff_id or not staff_name or not staff_email:
        return jsonify({'code': 400, 'message': '员工信息不完整'})
    
    try:
        # 生成生日图片
        image_path = ImageService.generate_birthday_image(staff_name)
        
        # 发送邮件
        success, error_msg = EmailService.send_birthday_email(
            staff_name,
            staff_email,
            image_path
        )
        
        # 记录日志（send_time 使用 UTC，展示时由 API 转为配置时区）
        log = EmailLog(
            staff_id=staff_id,
            staff_name=staff_name,
            staff_email=staff_email,
            birthday_date=staff_birth,
            status='success' if success else 'failed',
            error_message=error_msg,
            image_path=image_path if success else None,
            send_time=Config.now_shanghai()
        )
        db.session.add(log)
        db.session.commit()
        
        if success:
            return jsonify({
                'code': 200,
                'message': f'成功发送邮件给 {staff_name}'
            })
        else:
            return jsonify({
                'code': 500,
                'message': f'发送邮件失败: {error_msg}'
            })
            
    except Exception as e:
        import traceback
        # 记录错误日志
        log = EmailLog(
            staff_id=staff_id,
            staff_name=staff_name,
            staff_email=staff_email,
            birthday_date=staff_birth,
            status='failed',
            error_message=str(e),
            image_path=None,
            send_time=Config.now_shanghai()
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'code': 500,
            'message': f'发送邮件时发生错误: {str(e)}\n{traceback.format_exc()}'
        })

@bp.route('/poem', methods=['GET'])
def get_employee_poem():
    """获取员工的藏头诗（支持按ID或姓名查询）"""
    try:
        staff_id = request.args.get('staff_id')
        employee_name = request.args.get('name', '').strip()
        
        poem_obj = None
        if staff_id:
            try:
                poem_obj = EmployeePoem.get_by_staff_id(int(staff_id))
            except:
                pass
        
        if not poem_obj and employee_name:
            poem_obj = EmployeePoem.get_by_staff_name(employee_name)
        
        return jsonify({
            'code': 200,
            'data': {
                'poem': poem_obj.poem_text if poem_obj else '',
                'status': poem_obj.status if poem_obj else None
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取藏头诗失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

def _regenerate_poem_task(staff_id, employee_name, employee_gender):
    """后台任务：重新生成单个员工的藏头诗"""
    from app import _app_instance
    
    if _app_instance is None:
        print("错误：应用实例未初始化，无法执行后台任务")
        return
    
    with _app_instance.app_context():
        try:
            # 查找或创建记录，状态设为pending
            poem_obj = None
            if staff_id:
                poem_obj = EmployeePoem.get_by_staff_id(staff_id)
            else:
                poem_obj = EmployeePoem.get_by_staff_name(employee_name)
            
            if poem_obj:
                poem_obj.status = 'pending'
                poem_obj.error_message = None
                db.session.add(poem_obj)
            else:
                # 需要staff_id，如果只有name，需要查询staff表
                if not staff_id:
                    conn_str = (
                        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                        f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
                        f"DATABASE={Config.SQL_DATABASE};"
                        f"UID={Config.SQL_USERNAME};"
                        f"PWD={Config.SQL_PASSWORD}"
                    )
                    conn = pyodbc.connect(conn_str)
                    cursor = conn.cursor()
                    cursor.execute("SELECT id FROM staff WHERE name = ?", employee_name)
                    row = cursor.fetchone()
                    conn.close()
                    if row:
                        staff_id = row[0]
                    else:
                        print(f"未找到员工: {employee_name}")
                        return
                
                poem_obj = EmployeePoem(
                    staff_id=staff_id,
                    staff_name=employee_name,
                    status='pending'
                )
                db.session.add(poem_obj)
            db.session.commit()
            
            # 使用AI生成藏头诗（传入性别参数）
            raw_poem_text = PoemService.generate_poem(employee_name, gender=employee_gender)
            
            # 统一格式化诗句（移除标点符号）
            poem_text = PoemService.normalize_poem_format(raw_poem_text)
            
            if poem_text and poem_text.strip():
                # 更新记录为成功
                poem_obj.poem_text = poem_text
                poem_obj.status = 'success'
                poem_obj.error_message = None
                db.session.commit()
                print(f"成功重新生成藏头诗: {employee_name} (ID: {staff_id})")
            else:
                raise ValueError("生成失败（内容为空）")
                
        except Exception as e:
            error_msg = str(e)
            # 更新记录为失败
            if poem_obj:
                poem_obj.status = 'failed'
                poem_obj.error_message = error_msg
                db.session.commit()
            print(f"重新生成藏头诗失败: {employee_name} (ID: {staff_id}) - {error_msg}")

@bp.route('/poem/regenerate', methods=['POST'])
def regenerate_employee_poem():
    """重新生成单个员工的藏头诗（后台异步执行）"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        employee_name = data.get('name', '').strip()
        
        if not staff_id and not employee_name:
            return jsonify({
                'code': 400,
                'message': '员工ID或姓名不能为空'
            }), 400
        
        # 获取员工姓名和性别（如果只有ID）
        employee_gender = None
        if not employee_name and staff_id:
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
                f"DATABASE={Config.SQL_DATABASE};"
                f"UID={Config.SQL_USERNAME};"
                f"PWD={Config.SQL_PASSWORD}"
            )
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()
            cursor.execute("SELECT name, gender FROM staff WHERE id = ?", staff_id)
            row = cursor.fetchone()
            conn.close()
            if row:
                employee_name = row[0]
                employee_gender = row[1] if len(row) > 1 else None
            else:
                return jsonify({
                    'code': 404,
                    'message': '未找到该员工'
                }), 404
        elif staff_id:
            # 如果有ID，也查询性别
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
                f"DATABASE={Config.SQL_DATABASE};"
                f"UID={Config.SQL_USERNAME};"
                f"PWD={Config.SQL_PASSWORD}"
            )
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()
            cursor.execute("SELECT gender FROM staff WHERE id = ?", staff_id)
            row = cursor.fetchone()
            conn.close()
            if row:
                employee_gender = row[0]
        
        if not employee_name:
            return jsonify({
                'code': 400,
                'message': '员工姓名不能为空'
            }), 400
        
        # 使用线程池提交任务
        future = _poem_regenerate_executor.submit(_regenerate_poem_task, staff_id, employee_name, employee_gender)
        
        # 添加回调，确保任务完成后记录日志（线程池会自动管理线程生命周期）
        def task_done_callback(fut):
            try:
                fut.result()  # 获取结果，如果有异常会抛出
            except Exception as e:
                print(f"藏头诗重新生成任务异常: {e}")
        
        future.add_done_callback(task_done_callback)
        
        return jsonify({
            'code': 200,
            'message': '重新生成任务已启动，正在后台处理中，请稍后查看结果'
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'启动重新生成任务失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

@bp.route('/poem/regenerate-status', methods=['GET'])
def get_regenerate_status():
    """获取单个员工藏头诗重新生成的状态"""
    try:
        staff_id = request.args.get('staff_id')
        employee_name = request.args.get('name', '').strip()
        
        if not staff_id and not employee_name:
            return jsonify({
                'code': 400,
                'message': '员工ID或姓名不能为空'
            }), 400
        
        poem_obj = None
        if staff_id:
            try:
                poem_obj = EmployeePoem.get_by_staff_id(int(staff_id))
            except:
                pass
        
        if not poem_obj and employee_name:
            poem_obj = EmployeePoem.get_by_staff_name(employee_name)
        
        if poem_obj:
            return jsonify({
                'code': 200,
                'data': {
                    'status': poem_obj.status,
                    'poem': poem_obj.poem_text if poem_obj.status == 'success' else '',
                    'error_message': poem_obj.error_message
                }
            })
        else:
            return jsonify({
                'code': 200,
                'data': {
                    'status': None,
                    'poem': '',
                    'error_message': None
                }
            })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取状态失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

@bp.route('/poem', methods=['POST'])
def set_employee_poem():
    """设置员工的藏头诗"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        employee_name = data.get('name', '').strip()
        poem_text = data.get('poem', '').strip()
        
        if not staff_id and not employee_name:
            return jsonify({
                'code': 400,
                'message': '员工ID或姓名不能为空'
            }), 400
        
        # 查找或创建记录
        poem_obj = None
        if staff_id:
            poem_obj = EmployeePoem.get_by_staff_id(staff_id)
        elif employee_name:
            poem_obj = EmployeePoem.get_by_staff_name(employee_name)
        
        if poem_obj:
            poem_obj.poem_text = poem_text
            poem_obj.status = 'success' if poem_text else 'pending'
            poem_obj.error_message = None
        else:
            # 需要staff_id和staff_name，如果只有name，需要查询staff表
            if not staff_id and employee_name:
                # 查询staff表获取ID
                conn_str = (
                    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                    f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
                    f"DATABASE={Config.SQL_DATABASE};"
                    f"UID={Config.SQL_USERNAME};"
                    f"PWD={Config.SQL_PASSWORD}"
                )
                conn = pyodbc.connect(conn_str)
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM staff WHERE name = ?", employee_name)
                row = cursor.fetchone()
                conn.close()
                if row:
                    staff_id = row[0]
                else:
                    return jsonify({
                        'code': 404,
                        'message': '未找到该员工'
                    }), 404
            
            poem_obj = EmployeePoem(
                staff_id=staff_id,
                staff_name=employee_name,
                poem_text=poem_text,
                status='success' if poem_text else 'pending'
            )
            db.session.add(poem_obj)
        
        db.session.commit()
        return jsonify({
            'code': 200,
            'message': '藏头诗保存成功'
        })
    except Exception as e:
        import traceback
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'保存藏头诗失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

@bp.route('/poems', methods=['GET'])
def get_all_poems():
    """获取所有员工的藏头诗（返回字典：{staff_id: poem_text}）"""
    try:
        poems = EmployeePoem.get_all_poems()
        return jsonify({
            'code': 200,
            'data': poems
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取藏头诗列表失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

def _batch_generate_poems_task(overwrite=False):
    """后台任务：批量生成并保存所有员工的藏头诗"""
    from app import _app_instance
    
    if _app_instance is None:
        print("错误：应用实例未初始化，无法执行后台任务")
        return
    
    with _app_instance.app_context():
        try:
            # 连接SQL Server获取所有员工
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={Config.SQL_SERVER},{Config.SQL_PORT};"
                f"DATABASE={Config.SQL_DATABASE};"
                f"UID={Config.SQL_USERNAME};"
                f"PWD={Config.SQL_PASSWORD}"
            )
            
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()
            
            # 查询所有在职员工（包含性别信息）
            query = """
                SELECT id, name, gender
                FROM staff
                WHERE name IS NOT NULL AND name != ''
                  AND status = '在职'
                ORDER BY id
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()
            
            # 统计信息
            success_count = 0
            skip_count = 0
            error_count = 0
            
            # 为每个员工生成藏头诗
            for row in rows:
                staff_id, staff_name = row[0], row[1]
                staff_gender = row[2] if len(row) > 2 else None
                
                if not staff_name or not str(staff_name).strip():
                    continue
                
                staff_name = str(staff_name).strip()
                
                # 检查是否已存在（使用新表）
                existing_poem = EmployeePoem.get_by_staff_id(staff_id)
                if not overwrite and existing_poem and existing_poem.status == 'success' and existing_poem.poem_text:
                    skip_count += 1
                    continue
                
                # 创建或更新记录，状态设为pending
                if existing_poem:
                    existing_poem.status = 'pending'
                    existing_poem.error_message = None
                    db.session.add(existing_poem)
                else:
                    new_poem = EmployeePoem(
                        staff_id=staff_id,
                        staff_name=staff_name,
                        status='pending'
                    )
                    db.session.add(new_poem)
                db.session.commit()
                
                try:
                    # 使用AI生成藏头诗（传入性别参数）
                    raw_poem_text = PoemService.generate_poem(staff_name, gender=staff_gender)
                    
                    # 统一格式化诗句（移除标点符号）
                    poem_text = PoemService.normalize_poem_format(raw_poem_text)
                    
                    if poem_text and poem_text.strip():
                        # 更新记录为成功
                        if existing_poem:
                            existing_poem.poem_text = poem_text
                            existing_poem.status = 'success'
                            existing_poem.error_message = None
                        else:
                            new_poem.poem_text = poem_text
                            new_poem.status = 'success'
                        db.session.commit()
                        success_count += 1
                        print(f"成功生成藏头诗: {staff_name} (ID: {staff_id})")
                    else:
                        raise ValueError("生成失败（内容为空）")
                        
                except Exception as e:
                    error_count += 1
                    error_msg = str(e)
                    # 更新记录为失败
                    if existing_poem:
                        existing_poem.status = 'failed'
                        existing_poem.error_message = error_msg
                    else:
                        new_poem.status = 'failed'
                        new_poem.error_message = error_msg
                    db.session.commit()
                    print(f"生成藏头诗失败: {staff_name} (ID: {staff_id}) - {error_msg}")
            
            print(f"批量生成完成 - 总计: {len(rows)}, 成功: {success_count}, 跳过: {skip_count}, 失败: {error_count}")
            
        except Exception as e:
            import traceback
            print(f"后台任务执行失败: {e}\n{traceback.format_exc()}")

@bp.route('/poems/batch-generate', methods=['POST'])
def batch_generate_poems():
    """批量生成并保存所有员工的藏头诗（后台异步执行）"""
    try:
        data = request.json or {}
        overwrite = data.get('overwrite', False)  # 是否覆盖已存在的藏头诗
        
        # 在后台线程中执行生成任务
        thread = threading.Thread(target=_batch_generate_poems_task, args=(overwrite,))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'code': 200,
            'message': '批量生成任务已启动，正在后台处理中，请稍后查看结果'
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'启动批量生成任务失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

@bp.route('/poems/batch-status', methods=['GET'])
def get_batch_generate_status():
    """获取批量生成任务的状态"""
    try:
        from app.models.employee_poem import EmployeePoem
        
        # 统计各状态的数量
        total = EmployeePoem.query.count()
        pending = EmployeePoem.query.filter_by(status='pending').count()
        success = EmployeePoem.query.filter_by(status='success').count()
        failed = EmployeePoem.query.filter_by(status='failed').count()
        
        return jsonify({
            'code': 200,
            'data': {
                'total': total,
                'pending': pending,
                'success': success,
                'failed': failed
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            'code': 500,
            'message': f'获取状态失败: {str(e)}\n{traceback.format_exc()}'
        }), 500

