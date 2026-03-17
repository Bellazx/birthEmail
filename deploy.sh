#!/bin/bash

# 生日祝福系统 Docker 部署脚本

set -e

echo "=========================================="
echo "生日祝福系统 Docker 部署脚本"
echo "=========================================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "错误: Docker 未安装，请先安装Docker"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "错误: Docker Compose 未安装，请先安装Docker Compose"
    exit 1
fi

# 检查端口占用
echo "检查端口占用情况..."
if ss -tuln 2>/dev/null | grep -q ':5005 ' || lsof -i:5005 2>/dev/null | grep -q LISTEN; then
    echo "警告: 端口5005已被占用"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

if ss -tuln 2>/dev/null | grep -q ':8080 ' || lsof -i:8080 2>/dev/null | grep -q LISTEN; then
    echo "警告: 端口8080已被占用"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查现有容器
echo "检查现有容器..."
if docker ps -a --format '{{.Names}}' | grep -q '^birth-email-'; then
    echo "发现已存在的birth-email容器"
    read -p "是否停止并删除现有容器? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "停止并删除现有容器..."
        docker-compose down 2>/dev/null || docker compose down 2>/dev/null || true
    fi
fi

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p backend/uploads/images backend/uploads/generated
chmod -R 755 backend/uploads

# 构建并启动服务
echo "构建Docker镜像..."
if docker compose version &> /dev/null; then
    docker compose build
    echo "启动服务..."
    docker compose up -d
    echo "查看服务状态..."
    docker compose ps
else
    docker-compose build
    echo "启动服务..."
    docker-compose up -d
    echo "查看服务状态..."
    docker-compose ps
fi

# 等待服务启动
echo "等待服务启动..."
sleep 5

# 检查服务状态
echo "检查服务健康状态..."
if docker ps --format '{{.Names}}\t{{.Status}}' | grep -q 'birth-email-backend.*Up'; then
    echo "✓ 后端服务已启动"
else
    echo "✗ 后端服务启动失败，请查看日志: docker-compose logs backend"
fi

if docker ps --format '{{.Names}}\t{{.Status}}' | grep -q 'birth-email-frontend.*Up'; then
    echo "✓ 前端服务已启动"
else
    echo "✗ 前端服务启动失败，请查看日志: docker-compose logs frontend"
fi

echo ""
echo "=========================================="
echo "部署完成！"
echo "=========================================="
echo "前端访问地址: http://$(hostname -I | awk '{print $1}'):8080/birth-email/"
echo "后端API地址: http://$(hostname -I | awk '{print $1}'):5005/birth-email/api/"
echo ""
echo "常用命令:"
echo "  查看日志: docker-compose logs -f"
echo "  停止服务: docker-compose down"
echo "  重启服务: docker-compose restart"
echo "=========================================="


