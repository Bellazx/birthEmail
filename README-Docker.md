# Docker 部署说明

## 概述

本项目使用Docker Compose进行容器化部署，确保与服务器上其他Docker应用完全隔离。

## 隔离措施

1. **独立网络**: 使用独立的Docker网络 `birth-email-network`
2. **独立容器名称**: 
   - `birth-email-backend` (后端容器)
   - `birth-email-frontend` (前端容器)
3. **独立端口映射**:
   - 后端: 主机5005端口 → 容器5005端口
   - 前端: 主机8080端口 → 容器80端口

## 部署步骤

### 1. 检查现有容器（确保不影响其他应用）

```bash
# 查看现有容器
docker ps -a

# 查看现有网络
docker network ls
```

### 2. 构建和启动服务

```bash
# 在项目根目录执行
cd /opt/birthEmail

# 构建并启动所有服务
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 3. 验证部署

- 前端访问: http://服务器IP:8080/birth-email/
- 后端API: http://服务器IP:5005/birth-email/api/

### 4. 常用命令

```bash
# 停止服务
docker-compose down

# 停止并删除卷（注意：会删除上传的文件）
docker-compose down -v

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs backend
docker-compose logs frontend

# 进入容器
docker exec -it birth-email-backend bash
docker exec -it birth-email-frontend sh

# 更新代码后重新构建
docker-compose up -d --build
```

### 5. 环境变量配置

可以通过创建 `.env` 文件或设置环境变量来配置数据库连接：

```bash
# 创建 .env 文件（可选）
cat > .env << EOF
SQL_SERVER=10.119.2.152
SQL_PORT=1433
SQL_DATABASE=staff
SQL_USERNAME=staff
SQL_PASSWORD=Hr9rlZ4y
EOF
```

## 数据持久化

- `backend/uploads`: 上传的图片和生成的图片
- `backend/assets`: 静态资源（字体、背景图片等）

这些目录通过Docker卷映射到主机，确保数据持久化。

## 故障排查

### 查看容器状态
```bash
docker-compose ps
```

### 查看详细日志
```bash
docker-compose logs backend
docker-compose logs frontend
```

### 检查网络连接
```bash
# 检查网络
docker network inspect birth-email-network

# 测试后端连接
docker exec birth-email-frontend wget -O- http://birth-email-backend:5005/birth-email/api/config/email
```

### 重新构建
```bash
# 强制重新构建（不使用缓存）
docker-compose build --no-cache
docker-compose up -d
```

## 注意事项

1. **端口冲突**: 确保主机5005和8080端口未被占用
2. **数据库连接**: 确保容器可以访问SQL Server数据库（10.119.2.152:1433）
3. **文件权限**: 确保uploads目录有写入权限
4. **防火墙**: 如需外部访问，请开放相应端口

## 卸载

```bash
# 停止并删除容器、网络
docker-compose down

# 删除镜像（可选）
docker rmi birth-email-backend birth-email-frontend
```


