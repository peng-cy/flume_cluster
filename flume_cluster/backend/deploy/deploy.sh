#!/bin/bash

set -e

APP_NAME="flume-monitor"
INSTALL_DIR="/opt/flume-monitor"
SERVICE_NAME="flume-monitor"
USER_NAME="flume"

echo "=========================================="
echo "  Flume Cluster Monitor 部署脚本"
echo "=========================================="
echo ""

if [ "$EUID" -ne 0 ]; then 
    echo "请使用 root 权限运行此脚本"
    echo "sudo bash deploy.sh"
    exit 1
fi

echo "[1/7] 检查系统环境..."

if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "  Python 版本: $PYTHON_VERSION"

if ! command -v nginx &> /dev/null; then
    echo "  未检测到 Nginx，正在安装..."
    if command -v apt-get &> /dev/null; then
        apt-get update -qq
        apt-get install -y -qq nginx
    elif command -v yum &> /dev/null; then
        yum install -y -q nginx
    else
        echo "警告: 无法自动安装 Nginx，请手动安装后继续"
    fi
else
    echo "  Nginx: 已安装"
fi

echo ""
echo "[2/7] 创建运行用户和目录..."

if ! id -u "$USER_NAME" &>/dev/null; then
    useradd -r -s /usr/sbin/nologin "$USER_NAME"
    echo "  已创建用户: $USER_NAME"
else
    echo "  用户已存在: $USER_NAME"
fi

mkdir -p "$INSTALL_DIR"
mkdir -p "$INSTALL_DIR/backend/logs"
echo "  安装目录: $INSTALL_DIR"

echo ""
echo "[3/7] 复制项目文件..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")/.."

cp -r "$PROJECT_ROOT/dashboard.html" "$INSTALL_DIR/"
cp -r "$PROJECT_ROOT/agents.html" "$INSTALL_DIR/"
cp -r "$PROJECT_ROOT/config.html" "$INSTALL_DIR/"
cp -r "$PROJECT_ROOT/monitoring.html" "$INSTALL_DIR/"
cp -r "$PROJECT_ROOT/assets" "$INSTALL_DIR/"
cp -r "$PROJECT_ROOT/backend" "$INSTALL_DIR/"

rm -rf "$INSTALL_DIR/backend/libs"
rm -rf "$INSTALL_DIR/backend/__pycache__"
rm -rf "$INSTALL_DIR/backend/database/__pycache__"
rm -rf "$INSTALL_DIR/backend/scripts/__pycache__"

echo "  文件复制完成"

echo ""
echo "[4/7] 创建 Python 虚拟环境并安装依赖..."

if [ ! -d "$INSTALL_DIR/venv" ]; then
    python3 -m venv "$INSTALL_DIR/venv"
    echo "  虚拟环境已创建"
fi

source "$INSTALL_DIR/venv/bin/activate"
pip install --upgrade pip -q
pip install -r "$INSTALL_DIR/backend/requirements.txt" -q
echo "  依赖安装完成"
deactivate

echo ""
echo "[5/7] 配置 systemd 服务..."

cp "$INSTALL_DIR/backend/deploy/flume-monitor.service" /etc/systemd/system/"$SERVICE_NAME".service

chown -R "$USER_NAME":"$USER_NAME" "$INSTALL_DIR"

systemctl daemon-reload
systemctl enable "$SERVICE_NAME"
systemctl restart "$SERVICE_NAME"
echo "  服务已启动"

sleep 2
if systemctl is-active --quiet "$SERVICE_NAME"; then
    echo "  服务状态: 运行中"
else
    echo "  警告: 服务启动失败，请检查日志"
    journalctl -u "$SERVICE_NAME" --no-pager -n 20
fi

echo ""
echo "[6/7] 配置 Nginx..."

cp "$INSTALL_DIR/backend/deploy/nginx.conf" /etc/nginx/conf.d/"$APP_NAME".conf

if nginx -t &> /dev/null; then
    systemctl reload nginx
    echo "  Nginx 配置已生效"
else
    echo "  警告: Nginx 配置测试失败，请手动检查"
    nginx -t
fi

echo ""
echo "[7/7] 配置防火墙..."

if command -v firewall-cmd &> /dev/null; then
    firewall-cmd --permanent --add-service=http &> /dev/null
    firewall-cmd --permanent --add-service=https &> /dev/null
    firewall-cmd --reload &> /dev/null
    echo "  firewalld 已开放 80/443 端口"
elif command -v ufw &> /dev/null; then
    ufw allow 'Nginx Full' &> /dev/null
    echo "  ufw 已开放 80/443 端口"
else
    echo "  请手动开放 80 端口"
fi

echo ""
echo "=========================================="
echo "  部署完成！"
echo "=========================================="
echo ""
echo "访问地址: http://$(hostname -I | awk '{print $1}')"
echo ""
echo "常用命令:"
echo "  启动服务: systemctl start $SERVICE_NAME"
echo "  停止服务: systemctl stop $SERVICE_NAME"
echo "  重启服务: systemctl restart $SERVICE_NAME"
echo "  查看状态: systemctl status $SERVICE_NAME"
echo "  查看日志: journalctl -u $SERVICE_NAME -f"
echo "  后端日志: tail -f $INSTALL_DIR/backend/logs/error.log"
echo ""
echo "配置文件:"
echo "  环境配置: $INSTALL_DIR/backend/.env"
echo "  Nginx: /etc/nginx/conf.d/$APP_NAME.conf"
echo "  systemd: /etc/systemd/system/$SERVICE_NAME.service"
echo ""