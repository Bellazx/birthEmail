from app import db
from app.config import Config
from datetime import datetime

class EmailLog(db.Model):
    __tablename__ = 'birth_email_log'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    staff_id = db.Column(db.Integer)
    staff_name = db.Column(db.String(100))
    staff_email = db.Column(db.String(255))
    birthday_date = db.Column(db.String(50))  # 存储原始birth字符串，因为staff表的birth是nvarchar
    send_time = db.Column(db.DateTime, default=lambda: Config.now_shanghai())
    status = db.Column(db.String(20), nullable=False)  # 'success' 或 'failed'
    error_message = db.Column(db.Text)
    image_path = db.Column(db.String(500))
    
    def to_dict(self):
        # 格式化生日日期：将 1995.08.29 转换为 1995-08-29
        formatted_birthday = None
        if self.birthday_date:
            # 确保是字符串类型
            birthday_str = str(self.birthday_date)
            # 如果包含点号，替换为横线
            formatted_birthday = birthday_str.replace('.', '-')
        
        # 发送时间已按上海时间存储，直接格式化输出
        formatted_send_time = None
        if self.send_time:
            formatted_send_time = self.send_time.strftime('%Y-%m-%d %H:%M:%S')
        
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'staff_name': self.staff_name,
            'staff_email': self.staff_email,
            'birthday_date': formatted_birthday,
            'send_time': formatted_send_time,
            'status': self.status,
            'error_message': self.error_message,
            'image_path': self.image_path
        }

