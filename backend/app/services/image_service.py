from PIL import Image, ImageDraw, ImageFont, ImageTransform
import os
import math
import pytz
from datetime import datetime
from app.config import Config

class ImageService:
    """图片处理服务（参考原C#代码逻辑）"""
    
    @staticmethod
    def get_font_path(font_path):
        """
        获取字体的绝对路径
        如果是相对路径，则相对于assets/fonts目录
        支持以下格式：
        - 绝对路径：直接使用
        - fonts/xxx.ttf：相对于assets/fonts目录
        - xxx.ttf：相对于assets/fonts目录（兼容旧格式）
        """
        if os.path.isabs(font_path):
            # 已经是绝对路径
            return font_path
        else:
            # 相对路径，处理fonts/前缀
            if font_path.startswith('fonts/'):
                font_path = font_path[6:]  # 移除 'fonts/' 前缀（6个字符）
            
            # 使用Config的方法获取字体路径
            return Config.get_fonts_path(font_path)
    
    @staticmethod
    def load_font(font_path, font_size, bold=False):
        """
        加载字体
        Args:
            font_path: 字体文件路径
            font_size: 字体大小
            bold: 是否加粗（通过描边实现）
        """
        try:
            # 处理相对路径
            abs_font_path = ImageService.get_font_path(font_path)
            
            if os.path.exists(abs_font_path):
                return ImageFont.truetype(abs_font_path, int(font_size))
            else:
                # 如果指定的字体文件不存在，打印警告信息
                print(f"警告: 字体文件不存在: {abs_font_path}，尝试使用默认字体")
                # 尝试默认字体（优先使用assets/fonts目录下的字体）
                default_fonts = [
                    Config.get_fonts_path('FZMWFONT.TTF'),  # 方正喵呜体（与原C#代码一致）
                    Config.get_fonts_path('FZCSJW.TTF'),
                    Config.get_fonts_path('FZXSLKJT.TTF'),
                    # Linux系统字体路径
                    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
                    "/usr/share/fonts/truetype/arphic/uming.ttc",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    # Windows系统字体路径（开发环境）
                    "C:/Windows/Fonts/msyh.ttc",
                    "C:/Windows/Fonts/simhei.ttf",
                    "C:/Windows/Fonts/simsun.ttc"
                ]
                for df in default_fonts:
                    if os.path.exists(df):
                        print(f"使用备用字体: {df}")
                        return ImageFont.truetype(df, int(font_size))
                print("警告: 所有字体都不可用，使用系统默认字体")
                return ImageFont.load_default()
        except Exception as e:
            print(f"加载字体失败: {e}, 字体路径: {font_path}, 绝对路径: {abs_font_path if 'abs_font_path' in locals() else 'N/A'}")
            return ImageFont.load_default()
    
    @staticmethod
    def hex_to_rgb(hex_color):
        """将十六进制颜色转换为RGB元组"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 6:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        elif len(hex_color) == 8:  # 包含alpha通道
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4, 6))
        return (0, 0, 0)
    
    @staticmethod
    def draw_text_with_angle(img, text, x, y, font, fill_color, angle=0, bold=False):
        """
        在图片上绘制文字（支持旋转角度和加粗）
        参考原C#代码的JpgAddTextByAngel方法
        Args:
            img: 图片对象
            text: 文字内容
            x, y: 坐标
            font: 字体对象
            fill_color: 文字颜色
            angle: 旋转角度
            bold: 是否加粗（通过描边实现，模拟C#的FontStyle.Bold）
        """
        # 确保text是字符串类型
        if text is None:
            return
        text = str(text).strip()
        if not text:
            return
        
        draw = ImageDraw.Draw(img)
        
        if angle == 0:
            # 不旋转，直接绘制
            if bold:
                # 加粗效果：先绘制描边，再绘制文字
                # 描边颜色使用稍微深一点的颜色，或者使用fill_color
                outline_color = fill_color if len(fill_color) == 3 else fill_color[:3]
                # 在8个方向绘制描边
                for dx, dy in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
                    draw.text((x + dx, y + dy), text, fill=outline_color, font=font)
            draw.text((x, y), text, fill=fill_color, font=font)
        else:
            # 需要旋转
            # 创建一个足够大的临时图片来绘制文字
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # 创建临时图片，大小要能容纳旋转后的文字
            padding = max(text_width, text_height) * 2
            temp_size = (int(padding), int(padding))
            temp_img = Image.new('RGBA', temp_size, (255, 255, 255, 0))
            temp_draw = ImageDraw.Draw(temp_img)
            
            # 在临时图片中心绘制文字
            center_x, center_y = temp_size[0] // 2, temp_size[1] // 2
            if bold:
                # 加粗效果：先绘制描边
                outline_color = fill_color if len(fill_color) == 3 else fill_color[:3]
                for dx, dy in [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]:
                    temp_draw.text((center_x + dx, center_y + dy), text, 
                                  fill=outline_color, font=font, anchor='mm')
            temp_draw.text((center_x, center_y), text, 
                          fill=fill_color, font=font, anchor='mm')
            
            # 旋转临时图片（PIL的rotate是逆时针，所以用负角度）
            rotated = temp_img.rotate(-angle, center=(center_x, center_y), 
                                     expand=False, fillcolor=(255, 255, 255, 0))
            
            # 计算在原图上的粘贴位置（以x,y为旋转中心）
            paste_x = x - center_x
            paste_y = y - center_y
            
            # 将旋转后的文字粘贴到原图
            img.paste(rotated, (paste_x, paste_y), rotated)
    
    @staticmethod
    def generate_birthday_image(name, config_data=None):
        """
        生成生日祝福图片
        参考原C#代码的JpgAddText和JpgAddTextByAngel方法
        
        Args:
            name: 员工姓名
            config_data: 配置数据字典，如果为None则从配置文件读取
            
        Returns:
            生成的图片路径
        """
        if config_data is None:
            config = Config.load_config()
            config_data = config.get('image', {})
        
        # 检查是否在不合成名字列表中
        from app.models.birth_email_config import BirthEmailConfig
        no_synthesize_names = BirthEmailConfig.get_no_synthesize_names()
        is_no_synthesize = str(name).strip() in no_synthesize_names
        
        # 如果是不合成名字，使用{姓名}.jpg作为背景图
        if is_no_synthesize:
            bg_path = Config.get_images_path(f"{name}.jpg")
            if not os.path.exists(bg_path):
                raise FileNotFoundError(f"不合成名字的背景图片不存在: {bg_path}")
            
            # 打开图片
            img = Image.open(bg_path).convert('RGBA')
            
            # 只绘制日期落款，不绘制姓名
            signature_config = config_data.get('signature', {})
            date_font_path = config_data.get('dateFont', 'fonts/FZCSJW.TTF')
            
            # 绘制落款（从positionConfig中读取位置和文本）
            position_config = signature_config.get('positionConfig', {})
            default_pos = {}
            if position_config and isinstance(position_config, dict):
                default_pos = position_config.get('default', {})
            
            # 获取文本（优先从positionConfig，兼容旧代码从signature_config直接读取）
            sig_text = default_pos.get('text', '') if default_pos else signature_config.get('text', '')
            if not sig_text or not str(sig_text).strip():
                # 如果落款文字为空，自动使用当天日期（使用中国时区）
                # 格式：yyyy 年 MM 月 dd 日
                tz_shanghai = pytz.timezone('Asia/Shanghai')
                today = datetime.now(tz_shanghai)
                sig_text = f"{today.year} 年 {today.month:02d} 月 {today.day:02d} 日"
            else:
                sig_text = str(sig_text).strip()
            
            if sig_text:  # 只有非空字符串才绘制
                # 获取坐标（优先从positionConfig，兼容旧代码从signature_config直接读取）
                sig_x = default_pos.get('x') if default_pos else signature_config.get('x')
                sig_y = default_pos.get('y') if default_pos else signature_config.get('y')
                
                # 如果坐标未设置，使用默认位置（图片右下角，留出边距）
                if sig_x is None:
                    sig_x = img.width - 200  # 默认在右侧
                if sig_y is None:
                    sig_y = img.height - 50  # 默认在底部
                
                sig_font_size = signature_config.get('fontSize', 24)
                sig_font_color = signature_config.get('fontColor', '#8e693a')
                sig_angle = signature_config.get('angle', 0)
                sig_bold = signature_config.get('bold', True)  # 默认加粗，匹配C#的FontStyle.Bold
                
                sig_font = ImageService.load_font(date_font_path, sig_font_size)
                sig_rgb = ImageService.hex_to_rgb(sig_font_color)
                
                ImageService.draw_text_with_angle(
                    img, sig_text, sig_x, sig_y, sig_font, sig_rgb, sig_angle, bold=sig_bold
                )
            
            # 保存生成的图片
            os.makedirs(Config.GENERATED_IMAGES_FOLDER, exist_ok=True)
            import time
            output_filename = f"{name}_{int(time.time())}.jpg"
            output_path = os.path.join(Config.GENERATED_IMAGES_FOLDER, output_filename)
            
            # 转换为RGB模式保存为JPG（因为原系统保存为JPG）
            if img.mode == 'RGBA':
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[3])
                rgb_img.save(output_path, 'JPEG', quality=95)
            else:
                img.save(output_path, 'JPEG', quality=95)
            
            return output_path
        
        # 正常流程：合成姓名和日期
        # 加载背景图片（支持相对路径，相对于assets/images目录）
        bg_path = config_data.get('backgroundImagePath', '')
        
        # 如果背景图片路径为空，根据当前日期自动选择季节图片（使用中国时区）
        if not bg_path or bg_path.strip() == '':
            tz_shanghai = pytz.timezone('Asia/Shanghai')
            month = datetime.now(tz_shanghai).month
            # 判断季节：3-5月=春，6-8月=夏，9-11月=秋，12-2月=冬
            if month in [3, 4, 5]:
                season = 'spring'
            elif month in [6, 7, 8]:
                season = 'summer'
            elif month in [9, 10, 11]:
                season = 'autumn'
            else:
                season = 'winter'
            bg_path = f"{season}.jpg"
        
        if bg_path:
            # 处理相对路径
            if not os.path.isabs(bg_path):
                # 相对路径，相对于assets/images目录
                bg_path = Config.get_images_path(bg_path)
        
        if not bg_path or not os.path.exists(bg_path):
            raise FileNotFoundError(f"背景图片不存在: {bg_path}")
        
        # 打开图片
        img = Image.open(bg_path).convert('RGBA')
        
        # 获取配置（配置项名称与原C#代码保持一致）
        name_config = config_data.get('name', {})
        signature_config = config_data.get('signature', {})
        # 从配置中获取字体路径，如果没有则使用默认值
        m_font_path = config_data.get('mFont', 'fonts/FZXSLKJT.TTF')  # 对应C#: mFont
        date_font_path = config_data.get('dateFont', 'fonts/FZCSJW.TTF')  # 对应C#: dateFont
        
        # 调试信息：打印使用的字体路径
        print(f"生成生日图片 - 姓名字体: {m_font_path}, 落款字体: {date_font_path}")
        
        # 绘制姓名（确保name是字符串）
        if not name:
            raise ValueError("姓名不能为空")
        name = str(name).strip()
        if not name:
            raise ValueError("姓名不能为空")
        
        # 如果名字是两个字，在中间插入一个空格
        original_length = len(name)
        if original_length == 2:
            name = f"{name[0]} {name[1]}"
        
        # 获取姓名长度（用于位置配置，使用原始长度）
        name_length = original_length
        
        # 根据姓名长度获取坐标（如果配置了positionConfig）
        name_x = name_config.get('x', 100)
        name_y = name_config.get('y', 100)
        
        # 检查是否有按长度配置的坐标（支持根据姓名长度动态调整位置）
        position_config = name_config.get('positionConfig', {})
        if position_config and isinstance(position_config, dict):
            length_key = str(name_length)
            if length_key in position_config:
                pos = position_config[length_key]
                if isinstance(pos, dict):
                    name_x = pos.get('x', name_x)
                    name_y = pos.get('y', name_y)
        
        name_font_size = name_config.get('fontSize', 48)
        name_font_color = name_config.get('fontColor', '#000000')
        name_angle = name_config.get('angle', 0)
        name_bold = name_config.get('bold', False)  # 姓名默认不加粗
        
        # C#代码中考虑了四个字名字的处理情况
        # 如果是四个字，通常需要调整字体大小或位置，避免超出图片范围
        if name_length == 4:
            # 四个字的名字，可能需要稍微缩小字体或调整位置
            # 根据C#代码逻辑，可能需要将字体大小调整为原来的90%左右
            adjusted_font_size = int(name_font_size * 0.9)
            # 或者调整X坐标，向左移动一些（假设文字是从左到右绘制）
            # 这里可以根据实际情况调整，先实现字体大小调整
            name_font_size = adjusted_font_size
        
        name_font = ImageService.load_font(m_font_path, name_font_size)
        name_rgb = ImageService.hex_to_rgb(name_font_color)
        
        ImageService.draw_text_with_angle(
            img, name, name_x, name_y, name_font, name_rgb, name_angle, bold=name_bold
        )
        
        # 绘制落款（从positionConfig中读取位置和文本）
        position_config = signature_config.get('positionConfig', {})
        default_pos = {}
        if position_config and isinstance(position_config, dict):
            default_pos = position_config.get('default', {})
        
        # 获取文本（优先从positionConfig，兼容旧代码从signature_config直接读取）
        sig_text = default_pos.get('text', '') if default_pos else signature_config.get('text', '')
        if not sig_text or not str(sig_text).strip():
            # 如果落款文字为空，自动使用当天日期（使用中国时区）
            # 格式：yyyy 年 MM 月 dd 日
            tz_shanghai = pytz.timezone('Asia/Shanghai')
            today = datetime.now(tz_shanghai)
            sig_text = f"{today.year} 年 {today.month:02d} 月 {today.day:02d} 日"
        else:
            sig_text = str(sig_text).strip()
        
        if sig_text:  # 只有非空字符串才绘制
                # 获取坐标（优先从positionConfig，兼容旧代码从signature_config直接读取）
                sig_x = default_pos.get('x') if default_pos else signature_config.get('x')
                sig_y = default_pos.get('y') if default_pos else signature_config.get('y')
                
                # 如果坐标未设置，使用默认位置（图片右下角，留出边距）
                if sig_x is None:
                    sig_x = img.width - 200  # 默认在右侧
                if sig_y is None:
                    sig_y = img.height - 50  # 默认在底部
                
                sig_font_size = signature_config.get('fontSize', 24)
                sig_font_color = signature_config.get('fontColor', '#8e693a')
                sig_angle = signature_config.get('angle', 0)
                sig_bold = signature_config.get('bold', True)  # 默认加粗，匹配C#的FontStyle.Bold
                
                sig_font = ImageService.load_font(date_font_path, sig_font_size)
                sig_rgb = ImageService.hex_to_rgb(sig_font_color)
                
                ImageService.draw_text_with_angle(
                    img, sig_text, sig_x, sig_y, sig_font, sig_rgb, sig_angle, bold=sig_bold
                )
        
        # 绘制藏头诗（如果配置了）- 暂时隐藏
        # from app.models.employee_poem import EmployeePoem
        # # 根据姓名查找藏头诗
        # poem_obj = EmployeePoem.get_by_staff_name(name)
        # poem_text = poem_obj.poem_text if poem_obj and poem_obj.status == 'success' else ''
        # if poem_text and str(poem_text).strip():
        #     poem_config = config_data.get('poem', {})
        #     if poem_config:
        #         poem_x = poem_config.get('x', 100)
        #         poem_y = poem_config.get('y', 100)
        #         poem_font_size = poem_config.get('fontSize', 32)
        #         poem_font_color = poem_config.get('fontColor', '#000000')
        #         poem_angle = poem_config.get('angle', 0)
        #         poem_bold = poem_config.get('bold', False)
        #         poem_line_spacing = poem_config.get('lineSpacing', 1.5)  # 行间距倍数
        #         poem_font_path = poem_config.get('font', date_font_path)  # 默认使用日期字体
        #         
        #         # 加载字体
        #         poem_font = ImageService.load_font(poem_font_path, poem_font_size)
        #         poem_rgb = ImageService.hex_to_rgb(poem_font_color)
        #         
        #         # 分行绘制藏头诗（支持多行文本）
        #         poem_lines = str(poem_text).strip().split('\n')
        #         current_y = poem_y
        #         draw = ImageDraw.Draw(img)
        #         for line in poem_lines:
        #             line = line.strip()
        #             if line:  # 只绘制非空行
        #                 ImageService.draw_text_with_angle(
        #                     img, line, poem_x, current_y, poem_font, poem_rgb, poem_angle, bold=poem_bold
        #                 )
        #                 # 计算下一行的Y坐标（根据字体大小和行间距）
        #                 bbox = draw.textbbox((0, 0), line, font=poem_font)
        #                 line_height = (bbox[3] - bbox[1]) * poem_line_spacing
        #                 current_y += int(line_height)
        
        # 保存生成的图片
        os.makedirs(Config.GENERATED_IMAGES_FOLDER, exist_ok=True)
        import time
        output_filename = f"{name}_{int(time.time())}.jpg"
        output_path = os.path.join(Config.GENERATED_IMAGES_FOLDER, output_filename)
        
        # 转换为RGB模式保存为JPG（因为原系统保存为JPG）
        if img.mode == 'RGBA':
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            rgb_img.paste(img, mask=img.split()[3])  # 使用alpha通道作为mask
            rgb_img.save(output_path, 'JPEG', quality=95)
        else:
            img.save(output_path, 'JPEG', quality=95)
        
        return output_path
    
    @staticmethod
    def generate_preview_image(name, config_data=None):
        """
        生成预览图片（不保存，返回base64）
        
        Args:
            name: 预览用的姓名
            config_data: 配置数据字典，如果为None则从配置文件读取
            
        Returns:
            base64编码的图片数据
        """
        import base64
        from io import BytesIO
        
        if config_data is None:
            config = Config.load_config()
            config_data = config.get('image', {})
        
        # 加载背景图片（支持相对路径，相对于assets/images目录）
        bg_path = config_data.get('backgroundImagePath', '')
        
        # 如果背景图片路径为空，根据当前日期自动选择季节图片（使用中国时区）
        if not bg_path or bg_path.strip() == '':
            tz_shanghai = pytz.timezone('Asia/Shanghai')
            month = datetime.now(tz_shanghai).month
            # 判断季节：3-5月=春，6-8月=夏，9-11月=秋，12-2月=冬
            if month in [3, 4, 5]:
                season = 'spring'
            elif month in [6, 7, 8]:
                season = 'summer'
            elif month in [9, 10, 11]:
                season = 'autumn'
            else:
                season = 'winter'
            bg_path = f"{season}.jpg"
        
        if bg_path:
            # 处理相对路径
            if not os.path.isabs(bg_path):
                # 相对路径，相对于assets/images目录
                bg_path = Config.get_images_path(bg_path)
        
        if not bg_path or not os.path.exists(bg_path):
            raise FileNotFoundError(f"背景图片不存在: {bg_path}")
        
        img = Image.open(bg_path).convert('RGBA')
        
        # 获取配置（配置项名称与原C#代码保持一致）
        name_config = config_data.get('name', {})
        signature_config = config_data.get('signature', {})
        # 从配置中获取字体路径，如果没有则使用默认值
        m_font_path = config_data.get('mFont', 'fonts/FZXSLKJT.TTF')  # 对应C#: mFont
        date_font_path = config_data.get('dateFont', 'fonts/FZCSJW.TTF')  # 对应C#: dateFont
        
        # 调试信息：打印使用的字体路径
        print(f"生成生日图片 - 姓名字体: {m_font_path}, 落款字体: {date_font_path}")
        
        # 绘制姓名（确保name是字符串）
        if not name:
            raise ValueError("姓名不能为空")
        name = str(name).strip()
        if not name:
            raise ValueError("姓名不能为空")
        
        # 如果名字是两个字，在中间插入一个空格
        original_length = len(name)
        if original_length == 2:
            name = f"{name[0]} {name[1]}"
        
        # 获取姓名长度（用于位置配置，计算时不包含空格）
        name_length = original_length  # 使用原始长度来判断位置配置
        
        # 根据姓名长度获取坐标（如果配置了positionConfig）
        name_x = name_config.get('x', 100)
        name_y = name_config.get('y', 100)
        
        # 检查是否有按长度配置的坐标（支持根据姓名长度动态调整位置）
        position_config = name_config.get('positionConfig', {})
        if position_config and isinstance(position_config, dict):
            length_key = str(name_length)
            if length_key in position_config:
                pos = position_config[length_key]
                if isinstance(pos, dict):
                    name_x = pos.get('x', name_x)
                    name_y = pos.get('y', name_y)
        
        name_font_size = name_config.get('fontSize', 48)
        name_font_color = name_config.get('fontColor', '#000000')
        name_angle = name_config.get('angle', 0)
        name_bold = name_config.get('bold', False)  # 姓名默认不加粗
        
        # C#代码中考虑了四个字名字的处理情况
        # 如果是四个字，通常需要调整字体大小或位置，避免超出图片范围
        if name_length == 4:
            # 四个字的名字，可能需要稍微缩小字体或调整位置
            # 根据C#代码逻辑，可能需要将字体大小调整为原来的90%左右
            adjusted_font_size = int(name_font_size * 0.9)
            # 或者调整X坐标，向左移动一些（假设文字是从左到右绘制）
            # 这里可以根据实际情况调整，先实现字体大小调整
            name_font_size = adjusted_font_size
        
        name_font = ImageService.load_font(m_font_path, name_font_size)
        name_rgb = ImageService.hex_to_rgb(name_font_color)
        
        ImageService.draw_text_with_angle(
            img, name, name_x, name_y, name_font, name_rgb, name_angle, bold=name_bold
        )
        
        # 绘制落款（从positionConfig中读取位置和文本）
        position_config = signature_config.get('positionConfig', {})
        default_pos = {}
        if position_config and isinstance(position_config, dict):
            default_pos = position_config.get('default', {})
        
        # 获取文本（优先从positionConfig，兼容旧代码从signature_config直接读取）
        sig_text = default_pos.get('text', '') if default_pos else signature_config.get('text', '')
        if not sig_text or not str(sig_text).strip():
            # 如果落款文字为空，自动使用当天日期（使用中国时区）
            # 格式：yyyy 年 MM 月 dd 日
            tz_shanghai = pytz.timezone('Asia/Shanghai')
            today = datetime.now(tz_shanghai)
            sig_text = f"{today.year} 年 {today.month:02d} 月 {today.day:02d} 日"
        else:
            sig_text = str(sig_text).strip()
        
        if sig_text:  # 只有非空字符串才绘制
                # 获取坐标（优先从positionConfig，兼容旧代码从signature_config直接读取）
                sig_x = default_pos.get('x') if default_pos else signature_config.get('x')
                sig_y = default_pos.get('y') if default_pos else signature_config.get('y')
                
                # 如果坐标未设置，使用默认位置（图片右下角，留出边距）
                if sig_x is None:
                    sig_x = img.width - 200  # 默认在右侧
                if sig_y is None:
                    sig_y = img.height - 50  # 默认在底部
                
                sig_font_size = signature_config.get('fontSize', 24)
                sig_font_color = signature_config.get('fontColor', '#8e693a')
                sig_angle = signature_config.get('angle', 0)
                sig_bold = signature_config.get('bold', True)  # 默认加粗，匹配C#的FontStyle.Bold
                
                sig_font = ImageService.load_font(date_font_path, sig_font_size)
                sig_rgb = ImageService.hex_to_rgb(sig_font_color)
                
                ImageService.draw_text_with_angle(
                    img, sig_text, sig_x, sig_y, sig_font, sig_rgb, sig_angle, bold=sig_bold
                )
        
        # 绘制藏头诗（如果配置了）- 暂时隐藏
        # from app.models.employee_poem import EmployeePoem
        # # 根据姓名查找藏头诗
        # poem_obj = EmployeePoem.get_by_staff_name(name)
        # poem_text = poem_obj.poem_text if poem_obj and poem_obj.status == 'success' else ''
        # if poem_text and str(poem_text).strip():
        #     poem_config = config_data.get('poem', {})
        #     if poem_config:
        #         poem_x = poem_config.get('x', 100)
        #         poem_y = poem_config.get('y', 100)
        #         poem_font_size = poem_config.get('fontSize', 32)
        #         poem_font_color = poem_config.get('fontColor', '#000000')
        #         poem_angle = poem_config.get('angle', 0)
        #         poem_bold = poem_config.get('bold', False)
        #         poem_line_spacing = poem_config.get('lineSpacing', 1.5)  # 行间距倍数
        #         poem_font_path = poem_config.get('font', date_font_path)  # 默认使用日期字体
        #         
        #         # 加载字体
        #         poem_font = ImageService.load_font(poem_font_path, poem_font_size)
        #         poem_rgb = ImageService.hex_to_rgb(poem_font_color)
        #         
        #         # 分行绘制藏头诗（支持多行文本）
        #         poem_lines = str(poem_text).strip().split('\n')
        #         current_y = poem_y
        #         draw = ImageDraw.Draw(img)
        #         for line in poem_lines:
        #             line = line.strip()
        #             if line:  # 只绘制非空行
        #                 ImageService.draw_text_with_angle(
        #                     img, line, poem_x, current_y, poem_font, poem_rgb, poem_angle, bold=poem_bold
        #                 )
        #                 # 计算下一行的Y坐标（根据字体大小和行间距）
        #                 bbox = draw.textbbox((0, 0), line, font=poem_font)
        #                 line_height = (bbox[3] - bbox[1]) * poem_line_spacing
        #                 current_y += int(line_height)
        
        # 转换为base64
        buffer = BytesIO()
        if img.mode == 'RGBA':
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            rgb_img.paste(img, mask=img.split()[3])
            rgb_img.save(buffer, format='JPEG', quality=95)
        else:
            img.save(buffer, format='JPEG', quality=95)
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return img_base64
