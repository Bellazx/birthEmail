import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from app.config import Config

class EmailService:
    """邮件发送服务（参考原C#代码逻辑）"""
    
    @staticmethod
    def send_birthday_email(staff_name, staff_email, image_path, config_data=None):
        """
        发送生日祝福邮件
        参考原C#代码的sendmail方法
        
        Args:
            staff_name: 员工姓名
            staff_email: 员工邮箱
            image_path: 生成的图片路径
            config_data: 邮件配置数据字典，如果为None则从配置文件读取
            
        Returns:
            (success: bool, error_message: str)
        """
        if config_data is None:
            config = Config.load_config()
            config_data = config.get('email', {})
        
        try:
            # 读取配置（配置项名称与原C#代码保持一致）
            email_adr = config_data.get('emailAdr', '')  # 对应C#: emailAdr
            email_pwd = config_data.get('emailPwd', '')  # 对应C#: emailPwd
            email_port = config_data.get('emailPort', 25)  # 对应C#: mailport = 25 (硬编码)
            email_subject = config_data.get('emailSubject', '【来自图书馆的生日祝福】尊敬的{name}老师生日快乐！')
            email_content = config_data.get('emailContent', '亲爱的{name}，祝您生日快乐！')
            sender_name = config_data.get('senderName', '上海交大图书馆')  # 对应C#: 硬编码为"上海交大图书馆"
            need_bcc = config_data.get('needBcc', '0')  # 对应C#: needBcc
            bcc_email = config_data.get('bccEmail', '')  # 对应C#: bccEmail
            
            if not email_adr or not email_pwd:
                return False, "邮件配置不完整"
            
            # 创建邮件对象
            msg = MIMEMultipart('related')
            
            # 解析发件人邮箱，构建SMTP服务器地址
            mail_parts = email_adr.split('@')
            if len(mail_parts) != 2:
                return False, "发件人邮箱格式错误"
            
            # 支持手动配置SMTP服务器地址，如果没有配置则自动推导
            # 按照C#代码：client.Host = "smtp." + mailinfo[1];
            smtp_host = config_data.get('smtpHost', '')
            if not smtp_host:
                # 自动推导：从邮箱域名推导SMTP服务器地址
                smtp_host = f"smtp.{mail_parts[1]}"
            
            # 设置发件人
            # 使用标准格式：显示名称 <邮箱地址>
            # 注意：某些SMTP服务器可能会修改From字段，这里使用标准格式
            from email.header import Header
            from_name = Header(sender_name, 'utf-8').encode()
            msg['From'] = f'{from_name} <{email_adr}>'
            # msg['From'] = f"{sender_name} <{email_adr}>"
            msg['To'] = staff_email
            # 替换主题中的{name}占位符
            email_subject = email_subject.replace('{name}', staff_name)
            msg['Subject'] = email_subject
            
            # 密送（如果需要）
            if need_bcc == '1' and bcc_email:
                msg['Bcc'] = bcc_email
            
            # 邮件正文（HTML格式，替换{name}占位符）
            email_body = email_content.replace('{name}', staff_name)
            html_body = f"""
            <html>
              <head>
                <meta charset="UTF-8">
              </head>
              <body>
                <p>{email_body}</p>
                <p><img src="cid:birthday_image" alt="生日祝福"></p>
              </body>
            </html>
            """
            
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))
            
            # 添加图片附件
            with open(image_path, 'rb') as f:
                img_data = f.read()
            img = MIMEImage(img_data)
            img.add_header('Content-ID', '<birthday_image>')
            img.add_header('Content-Disposition', 'inline', filename='birthday.jpg')
            msg.attach(img)
            
            # 发送邮件
            # 完全按照C#代码逻辑：
            # client.Port = mailport; // 端口25（硬编码）
            # client.Host = "smtp." + mailinfo[1]; // SMTP服务器地址
            # client.EnableSsl = false; // SSL禁用（硬编码）
            # client.Credentials = new System.Net.NetworkCredential(mailinfo[0], mailpwd); // 只使用用户名部分
            
            # 创建SMTP客户端（不使用SSL，对应C#: EnableSsl = false）
            server = smtplib.SMTP(smtp_host, email_port)
            
            # 登录（只使用用户名部分，对应C#: mailinfo[0]）
            # 注意：如果认证失败，可能需要尝试使用完整邮箱地址
            try:
                server.login(mail_parts[0], email_pwd)
            except smtplib.SMTPAuthenticationError:
                # 如果用户名部分失败，尝试使用完整邮箱地址（某些SMTP服务器可能需要）
                try:
                    server.login(email_adr, email_pwd)
                except smtplib.SMTPAuthenticationError as e:
                    server.quit()
                    return False, f"SMTP认证失败。尝试的配置：\n  SMTP服务器: {smtp_host}\n  端口: {email_port}\n  用户名（尝试1）: {mail_parts[0]}\n  用户名（尝试2）: {email_adr}\n  错误: {str(e)}\n  请检查：\n  1. SMTP服务器地址是否正确（当前: {smtp_host}，可能需要使用其他地址如 proxy188.sjtu.edu.cn）\n  2. 密码/授权码是否正确\n  3. 是否需要使用授权码而不是登录密码"
            
            # 发送邮件（对应C#: client.Send(mailMsg)）
            server.send_message(msg)
            
            # 关闭连接
            server.quit()
            
            return True, None
            
        except Exception as e:
            import traceback
            error_msg = f"{str(e)}\n{traceback.format_exc()}"
            return False, error_msg
