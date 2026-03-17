from app import create_app
import logging
import os
from datetime import datetime

# 配置日志
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)

# 日志文件名：按日期命名
log_filename = os.path.join(log_dir, f'app_{datetime.now().strftime("%Y%m%d")}.log')

# 配置日志格式
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),  # 文件日志
        logging.StreamHandler()  # 控制台日志
    ]
)

# 创建应用
app = create_app()

if __name__ == '__main__':
    logging.info("=" * 50)
    logging.info("后端服务启动")
    logging.info(f"日志文件: {log_filename}")
    logging.info("=" * 50)
    # 在 debug 模式下禁用 reloader，避免定时任务重复注册
    # 如果需要热重载，可以手动重启服务
    app.run(debug=True, host='0.0.0.0', port=5005, use_reloader=False)

