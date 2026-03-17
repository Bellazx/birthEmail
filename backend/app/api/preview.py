from flask import Blueprint, request, jsonify
from app.services.image_service import ImageService
from app.config import Config

bp = Blueprint('preview', __name__)

@bp.route('', methods=['POST'])
def generate_preview():
    """生成预览图片"""
    data = request.json
    
    # 获取姓名字符串（优先使用 previewName，兼容 name）
    name = data.get('previewName') or data.get('name', '张三')
    if name is None:
        name = '张三'
    # 如果 name 是字典（配置对象），说明前端传错了，使用默认值
    if isinstance(name, dict):
        name = '张三'
    name = str(name).strip() or '张三'
    
    # 获取姓名长度，用于确定位置
    name_length = len(name)
    
    # 从数据库加载图片配置
    from app.models.birth_email_config import BirthEmailConfig
    try:
        image_config = BirthEmailConfig.get_image_config()
    except:
        # 如果数据库读取失败，使用配置文件
        config = Config.load_config()
        image_config = config.get('image', {})
    
    # 根据姓名长度确定位置（如果配置了positionConfig）
    if 'name' in image_config and 'positionConfig' in image_config['name']:
        position_config = image_config['name'].get('positionConfig', {})
        if position_config and isinstance(position_config, dict):
            length_key = str(name_length)
            if length_key in position_config:
                pos = position_config[length_key]
                if isinstance(pos, dict):
                    # 使用配置中对应长度的坐标
                    image_config['name']['x'] = pos.get('x', image_config['name'].get('x', 200))
                    image_config['name']['y'] = pos.get('y', image_config['name'].get('y', 100))
                    print(f"根据姓名长度 {name_length} 调整位置: x={image_config['name']['x']}, y={image_config['name']['y']}")
    
    # 移除背景图片路径的验证，因为ImageService会根据当前日期自动选择季节图片
    # if not image_config.get('backgroundImagePath'):
    #     return jsonify({'code': 404, 'message': '未找到图片配置，请先上传背景图片'})
    
    # 确保字体配置被正确传递（mFont和dateFont）
    # 这些配置应该已经在image_config中了，但确保它们存在
    if 'mFont' not in image_config:
        image_config['mFont'] = 'fonts/FZXSLKJT.TTF'  # 默认字体
    if 'dateFont' not in image_config:
        image_config['dateFont'] = 'fonts/FZCSJW.TTF'  # 默认字体
    
    # 使用请求中的参数覆盖配置（如果提供）
    # 检查 name 配置对象（可能是 data['name'] 或 data['nameConfig']）
    name_config = data.get('name') or data.get('nameConfig')
    if name_config and isinstance(name_config, dict):
        if 'name' not in image_config:
            image_config['name'] = {}
        if 'x' in name_config:
            image_config['name']['x'] = name_config['x']
        if 'y' in name_config:
            image_config['name']['y'] = name_config['y']
        if 'fontSize' in name_config:
            image_config['name']['fontSize'] = name_config['fontSize']
        if 'fontColor' in name_config:
            image_config['name']['fontColor'] = name_config['fontColor']
        if 'angle' in name_config:
            image_config['name']['angle'] = name_config['angle']
    
    if 'signature' in data:
        if 'signature' not in image_config:
            image_config['signature'] = {}
        if 'x' in data['signature']:
            image_config['signature']['x'] = data['signature']['x']
        if 'y' in data['signature']:
            image_config['signature']['y'] = data['signature']['y']
        if 'text' in data['signature']:
            image_config['signature']['text'] = data['signature']['text']
        if 'fontSize' in data['signature']:
            image_config['signature']['fontSize'] = data['signature']['fontSize']
        if 'fontColor' in data['signature']:
            image_config['signature']['fontColor'] = data['signature']['fontColor']
        if 'angle' in data['signature']:
            image_config['signature']['angle'] = data['signature']['angle']
    
    # 兼容旧的API格式
    if 'name_x' in data:
        if 'name' not in image_config:
            image_config['name'] = {}
        image_config['name']['x'] = data['name_x']
    if 'name_y' in data:
        if 'name' not in image_config:
            image_config['name'] = {}
        image_config['name']['y'] = data['name_y']
    if 'name_font_size' in data:
        if 'name' not in image_config:
            image_config['name'] = {}
        image_config['name']['fontSize'] = data['name_font_size']
    if 'name_font_color' in data:
        if 'name' not in image_config:
            image_config['name'] = {}
        image_config['name']['fontColor'] = data['name_font_color']
    
    # 签名位置和文本现在从positionConfig中读取，不再单独处理signature_x、signature_y、signature_text
    if 'signature_font_size' in data:
        if 'signature' not in image_config:
            image_config['signature'] = {}
        image_config['signature']['fontSize'] = data['signature_font_size']
    if 'signature_font_color' in data:
        if 'signature' not in image_config:
            image_config['signature'] = {}
        image_config['signature']['fontColor'] = data['signature_font_color']
    
    # 更新藏头诗配置（如果提供）
    if 'poem' in data:
        if 'poem' not in image_config:
            image_config['poem'] = {}
        for key in ['x', 'y', 'fontSize', 'fontColor', 'angle', 'bold', 'lineSpacing', 'font']:
            if key in data['poem']:
                image_config['poem'][key] = data['poem'][key]
    
    try:
        img_base64 = ImageService.generate_preview_image(name, image_config)
        return jsonify({
            'code': 200,
            'data': {
                'image': f'data:image/jpeg;base64,{img_base64}'
            }
        })
    except Exception as e:
        import traceback
        return jsonify({'code': 500, 'message': f'生成预览失败: {str(e)}\n{traceback.format_exc()}'})
