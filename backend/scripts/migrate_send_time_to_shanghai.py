#!/usr/bin/env python3
"""
将 birth_email_log 表中已有的 send_time 从 UTC 转为上海时间并写回。
假定当前库里存的是服务器本地时间（多为 UTC），转为 Asia/Shanghai 后更新。

推荐用法（在 backend 目录下，与启动应用相同环境）：
  flask migrate-send-time-to-shanghai
  # 若未设置 FLASK_APP：set FLASK_APP=run.py 或 export FLASK_APP=run.py 后再执行

或直接运行本脚本（需已安装项目依赖）：
  cd /opt/birthEmail/backend && python scripts/migrate_send_time_to_shanghai.py
"""
import os
import sys

# 确保 backend 为当前工作目录，并加入路径
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

def main():
    from app import create_app
    from app.models.email_log import EmailLog
    from app.config import Config
    from app import db

    app = create_app()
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

if __name__ == '__main__':
    main()
