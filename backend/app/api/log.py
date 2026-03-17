from flask import Blueprint, request, jsonify
from app.models.email_log import EmailLog
from app import db
from datetime import datetime, date
from sqlalchemy import func

bp = Blueprint('log', __name__)

@bp.route('', methods=['GET'])
def get_logs():
    """查询邮件发送日志"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    status = request.args.get('status')
    
    query = EmailLog.query
    
    # 日期筛选：处理日期字符串，确保包含完整的时间范围
    if start_date:
        # 如果只传日期（YYYY-MM-DD），则从当天的00:00:00开始
        if 'T' not in start_date:
            start_date = f"{start_date}T00:00:00"
        query = query.filter(EmailLog.send_time >= datetime.fromisoformat(start_date))
    if end_date:
        # 如果只传日期（YYYY-MM-DD），则到当天的23:59:59结束
        if 'T' not in end_date:
            end_date = f"{end_date}T23:59:59"
        query = query.filter(EmailLog.send_time <= datetime.fromisoformat(end_date))
    
    # 状态筛选
    if status:
        query = query.filter(EmailLog.status == status)
    
    # 分页
    pagination = query.order_by(EmailLog.send_time.desc()).paginate(
        page=page, per_page=page_size, error_out=False
    )
    
    logs = [log.to_dict() for log in pagination.items]
    
    return jsonify({
        'code': 200,
        'data': {
            'list': logs,
            'total': pagination.total,
            'page': page,
            'page_size': page_size,
            'pages': pagination.pages
        }
    })

@bp.route('/statistics', methods=['GET'])
def get_statistics():
    """获取统计信息"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = EmailLog.query
    
    # 日期筛选：处理日期字符串，确保包含完整的时间范围
    if start_date:
        # 如果只传日期（YYYY-MM-DD），则从当天的00:00:00开始
        if 'T' not in start_date:
            start_date = f"{start_date}T00:00:00"
        query = query.filter(EmailLog.send_time >= datetime.fromisoformat(start_date))
    if end_date:
        # 如果只传日期（YYYY-MM-DD），则到当天的23:59:59结束
        if 'T' not in end_date:
            end_date = f"{end_date}T23:59:59"
        query = query.filter(EmailLog.send_time <= datetime.fromisoformat(end_date))
    
    # 统计总数
    total = query.count()
    
    # 统计成功数
    success_count = query.filter(EmailLog.status == 'success').count()
    
    # 统计失败数
    failed_count = query.filter(EmailLog.status == 'failed').count()
    
    # 成功率
    success_rate = (success_count / total * 100) if total > 0 else 0
    
    return jsonify({
        'code': 200,
        'data': {
            'today_count': total,  # 前端期望的字段名
            'total': total,  # 保留兼容性
            'success_count': success_count,
            'failed_count': failed_count,
            'success_rate': round(success_rate, 2)
        }
    })

@bp.route('/recent-failures', methods=['GET'])
def get_recent_failures():
    """获取最近的失败记录（用于调试）"""
    limit = request.args.get('limit', 10, type=int)
    
    failures = EmailLog.query.filter(
        EmailLog.status == 'failed'
    ).order_by(
        EmailLog.send_time.desc()
    ).limit(limit).all()
    
    logs = [log.to_dict() for log in failures]
    
    return jsonify({
        'code': 200,
        'data': {
            'list': logs,
            'total': len(logs)
        }
    })

