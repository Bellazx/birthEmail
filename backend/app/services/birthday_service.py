import pyodbc
from datetime import datetime, date
import re
import pytz
from app.config import Config

class BirthdayService:
    """生日查询服务"""
    
    @staticmethod
    def parse_birth_date(birth_str):
        """
        解析生日字符串，提取月日信息
        支持多种日期格式：
        - YYYY.MM.DD (主要格式，如：1995.08.29)
        - YYYY-MM-DD, YYYY/MM/DD
        - MM-DD, MM/DD, MM.DD
        - YYYYMMDD, MMDD
        
        Args:
            birth_str: 生日字符串
            
        Returns:
            tuple: (month, day) 或 None
        """
        if not birth_str:
            return None
        
        birth_str = str(birth_str).strip()
        
        # 尝试多种日期格式（优先匹配点号格式，因为这是主要格式）
        patterns = [
            r'(\d{4})\.(\d{1,2})\.(\d{1,2})',  # YYYY.MM.DD (主要格式)
            r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})',  # YYYY-MM-DD 或 YYYY/MM/DD
            r'(\d{1,2})\.(\d{1,2})',  # MM.DD
            r'(\d{1,2})[-/](\d{1,2})',  # MM-DD 或 MM/DD
            r'(\d{4})(\d{2})(\d{2})',  # YYYYMMDD
            r'(\d{2})(\d{2})',  # MMDD
        ]
        
        for pattern in patterns:
            match = re.match(pattern, birth_str)
            if match:
                groups = match.groups()
                if len(groups) == 3:  # 包含年份
                    year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                else:  # 只有月日
                    month, day = int(groups[0]), int(groups[1])
                
                # 验证月日有效性
                if 1 <= month <= 12 and 1 <= day <= 31:
                    return (month, day)
        
        return None
    
    @staticmethod
    def get_today_birthday_staff():
        """
        从SQL Server查询今天过生日的员工
        注意：staff表的birth字段是nvarchar类型，需要解析字符串
        
        Returns:
            list: 员工信息列表，每个元素包含 id, name, email, birth
        """
        # 使用中国时区获取当天日期
        tz_shanghai = pytz.timezone('Asia/Shanghai')
        today = datetime.now(tz_shanghai).date()
        target_month = today.month
        target_day = today.day
        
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
            
            # 查询所有有邮箱的在职员工（birth字段是nvarchar，需要在Python中解析）
            query = """
                SELECT id, name, email, birth, gender, depart
                FROM staff
                WHERE email IS NOT NULL AND email != '' 
                  AND birth IS NOT NULL AND birth != ''
                  AND status = '在职'
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            staff_list = []
            for row in rows:
                birth_str = row[3] if row[3] else ''
                birth_date = BirthdayService.parse_birth_date(birth_str)
                
                # 检查是否是今天生日
                if birth_date and birth_date[0] == target_month and birth_date[1] == target_day:
                    staff_list.append({
                        'id': row[0],
                        'name': row[1] if row[1] else '',
                        'email': row[2] if row[2] else '',
                        'birth': birth_str,
                        'gender': row[4] if len(row) > 4 and row[4] else '',
                        'depart': row[5] if len(row) > 5 and row[5] else ''
                    })
            
            cursor.close()
            conn.close()
            
            return staff_list
            
        except Exception as e:
            print(f"查询生日员工失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

