# Flume Cluster Monitor 部署指南

## 系统要求

- 操作系统: CentOS 7+ / Ubuntu 18.04+
- Python: 3.8+
- 内存: 最低 512MB，推荐 2GB+
- 磁盘: 最低 1GB 可用空间

## 快速部署（推荐）

### 1. 上传项目到服务器

将整个 `flume_cluster` 目录上传到服务器，例如 `/tmp/flume_cluster`

### 2. 修改环境配置

编辑 `backend/.env` 文件，配置 ClickHouse 连接信息：

```bash
cd /tmp/flume_cluster/backend
vi .env
```

修改以下配置（根据你的实际情况）：

```
USE_MEMORY_STORE=false
CLICKHOUSE_HOST=你的ClickHouse地址
CLICKHOUSE_PORT=8123
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=你的密码
CLICKHOUSE_DATABASE=flume_monitor
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
```

### 3. 执行部署脚本

```bash
cd /tmp/flume_cluster/backend/deploy
chmod +x deploy.sh
sudo bash deploy.sh
```

部署完成后，访问 `http://服务器IP` 即可打开仪表盘。

---

## 手动部署

### 1. 安装依赖

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx
```

**CentOS/RHEL:**
```bash
sudo yum install -y python3 python3-venv python3-pip nginx
```

### 2. 创建项目目录和用户

```bash
sudo useradd -r -s /usr/sbin/nologin flume
sudo mkdir -p /opt/flume-monitor
sudo chown flume:flume /opt/flume-monitor
```

### 3. 复制项目文件

```bash
# 假设项目在 /tmp/flume_cluster
sudo cp -r /tmp/flume_cluster/dashboard.html /opt/flume-monitor/
sudo cp -r /tmp/flume_cluster/agents.html /opt/flume-monitor/
sudo cp -r /tmp/flume_cluster/config.html /opt/flume-monitor/
sudo cp -r /tmp/flume_cluster/monitoring.html /opt/flume-monitor/
sudo cp -r /tmp/flume_cluster/assets /opt/flume-monitor/
sudo cp -r /tmp/flume_cluster/backend /opt/flume-monitor/

sudo mkdir -p /opt/flume-monitor/backend/logs
sudo chown -R flume:flume /opt/flume-monitor
```

### 4. 创建虚拟环境并安装依赖

```bash
sudo -u flume python3 -m venv /opt/flume-monitor/venv
sudo -u flume /opt/flume-monitor/venv/bin/pip install --upgrade pip
sudo -u flume /opt/flume-monitor/venv/bin/pip install -r /opt/flume-monitor/backend/requirements.txt
```

### 5. 配置 systemd 服务

```bash
sudo cp /opt/flume-monitor/backend/deploy/flume-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable flume-monitor
sudo systemctl start flume-monitor
```

检查服务状态：
```bash
sudo systemctl status flume-monitor
```

### 6. 配置 Nginx

```bash
sudo cp /opt/flume-monitor/backend/deploy/nginx.conf /etc/nginx/conf.d/flume-monitor.conf
sudo nginx -t
sudo systemctl reload nginx
```

### 7. 开放防火墙

**firewalld (CentOS):**
```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --reload
```

**ufw (Ubuntu):**
```bash
sudo ufw allow 'Nginx Full'
```

---

## 配置说明

### 环境变量配置（.env）

| 变量 | 说明 | 默认值 |
|------|------|--------|
| USE_MEMORY_STORE | 使用内存模式（无需数据库） | true |
| CLICKHOUSE_HOST | ClickHouse 地址 | localhost |
| CLICKHOUSE_PORT | ClickHouse 端口 | 8123 |
| CLICKHOUSE_USER | ClickHouse 用户名 | default |
| CLICKHOUSE_PASSWORD | ClickHouse 密码 | （空） |
| CLICKHOUSE_DATABASE | 数据库名 | flume_monitor |
| FLASK_HOST | 监听地址 | 0.0.0.0 |
| FLASK_PORT | 监听端口 | 5000 |

### Gunicorn 配置

配置文件: `backend/gunicorn_config.py`

- worker 数量: CPU 核心数 * 2 + 1（最多 8 个）
- worker 类型: gevent（异步，支持高并发）
- 超时时间: 30 秒
- 日志目录: `backend/logs/`

---

## 常用命令

```bash
# 启动服务
sudo systemctl start flume-monitor

# 停止服务
sudo systemctl stop flume-monitor

# 重启服务
sudo systemctl restart flume-monitor

# 查看状态
sudo systemctl status flume-monitor

# 实时查看日志
sudo journalctl -u flume-monitor -f

# 查看后端错误日志
sudo tail -f /opt/flume-monitor/backend/logs/error.log

# 查看后端访问日志
sudo tail -f /opt/flume-monitor/backend/logs/access.log

# 重新加载 Nginx
sudo systemctl reload nginx

# 测试 Nginx 配置
sudo nginx -t
```

---

## 版本更新

```bash
# 1. 上传新版本文件到服务器（例如 /tmp/flume_cluster_new）

# 2. 备份当前版本
sudo cp -r /opt/flume-monitor /opt/flume-monitor.backup

# 3. 更新前端文件
sudo cp /tmp/flume_cluster_new/dashboard.html /opt/flume-monitor/
sudo cp /tmp/flume_cluster_new/agents.html /opt/flume-monitor/
sudo cp /tmp/flume_cluster_new/config.html /opt/flume-monitor/
sudo cp /tmp/flume_cluster_new/monitoring.html /opt/flume-monitor/
sudo rm -rf /opt/flume-monitor/assets
sudo cp -r /tmp/flume_cluster_new/assets /opt/flume-monitor/

# 4. 更新后端文件
sudo rm -rf /opt/flume-monitor/backend
sudo cp -r /tmp/flume_cluster_new/backend /opt/flume-monitor/

# 5. 更新依赖（如果 requirements.txt 有变化）
sudo -u flume /opt/flume-monitor/venv/bin/pip install -r /opt/flume-monitor/backend/requirements.txt

# 6. 设置权限
sudo chown -R flume:flume /opt/flume-monitor

# 7. 重启服务
sudo systemctl restart flume-monitor
```

---

## 故障排查

### 服务无法启动

查看服务日志:
```bash
sudo journalctl -u flume-monitor -n 50 --no-pager
```

### API 返回 500 错误

查看后端错误日志:
```bash
sudo tail -100 /opt/flume-monitor/backend/logs/error.log
```

### Nginx 502 Bad Gateway

检查后端服务是否运行:
```bash
sudo systemctl status flume-monitor
curl http://127.0.0.1:5000/api/health
```

### ClickHouse 连接失败

1. 确认 ClickHouse 服务是否运行
2. 检查 `.env` 中的连接配置
3. 测试网络连通性:
```bash
telnet your-clickhouse-host 8123
```

---

## 生产环境建议

1. **配置 HTTPS**: 使用 Let's Encrypt 免费证书
2. **配置域名**: 修改 Nginx 配置中的 `server_name`
3. **日志轮转**: 配置 logrotate 管理日志文件
4. **监控告警**: 配置服务健康检查和告警
5. **数据库备份**: 定期备份 ClickHouse 数据