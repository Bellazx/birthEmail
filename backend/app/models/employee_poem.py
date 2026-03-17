from app import db
from datetime import datetime

class EmployeePoem(db.Model):
    """员工藏头诗表"""
    __tablename__ = 'employee_poem'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    staff_id = db.Column(db.Integer, nullable=False, comment='员工ID（关联staff表）')
    staff_name = db.Column(db.String(100), nullable=False, comment='员工姓名')
    poem_text = db.Column(db.Text, comment='藏头诗内容（多行文本，用换行符分隔）')
    status = db.Column(db.String(20), default='pending', comment='状态：pending（生成中）/success（成功）/failed（失败）')
    error_message = db.Column(db.Text, comment='错误信息（如果生成失败）')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'staff_name': self.staff_name,
            'poem_text': self.poem_text,
            'status': self.status,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def get_by_staff_id(staff_id):
        """根据员工ID获取藏头诗"""
        return EmployeePoem.query.filter_by(staff_id=staff_id).first()
    
    @staticmethod
    def get_by_staff_name(staff_name):
        """根据员工姓名获取藏头诗"""
        return EmployeePoem.query.filter_by(staff_name=staff_name).first()
    
    @staticmethod
    def get_all_poems():
        """获取所有员工的藏头诗（返回字典：{staff_id: poem_text}）"""
        poems = EmployeePoem.query.filter_by(status='success').all()
        result = {}
        for poem in poems:
            result[poem.staff_id] = poem.poem_text
        return result
    
    @staticmethod
    def get_all_poems_dict():
        """获取所有员工的藏头诗（返回完整字典：{staff_id: {poem_text, status, ...}}）"""
        poems = EmployeePoem.query.all()
        result = {}
        for poem in poems:
            result[poem.staff_id] = poem.to_dict()
        return result


