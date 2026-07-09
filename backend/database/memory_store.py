from datetime import datetime, timedelta
import random

MEMORY_AGENTS = [
    {'agent_name': 'agent-node-01', 'host_ip': '10.0.1.101', 'status': 'running', 'collect_rate': 2100, 'channel_fill_rate': 58.0, 'last_heartbeat': datetime.now().isoformat()},
    {'agent_name': 'agent-node-02', 'host_ip': '10.0.1.102', 'status': 'running', 'collect_rate': 3800, 'channel_fill_rate': 72.0, 'last_heartbeat': datetime.now().isoformat()},
    {'agent_name': 'agent-node-03', 'host_ip': '10.0.1.103', 'status': 'running', 'collect_rate': 1500, 'channel_fill_rate': 89.0, 'last_heartbeat': datetime.now().isoformat()},
    {'agent_name': 'agent-node-04', 'host_ip': '10.0.1.104', 'status': 'running', 'collect_rate': 2700, 'channel_fill_rate': 45.0, 'last_heartbeat': datetime.now().isoformat()},
    {'agent_name': 'agent-node-05', 'host_ip': '10.0.1.105', 'status': 'running', 'collect_rate': 1200, 'channel_fill_rate': 33.0, 'last_heartbeat': datetime.now().isoformat()},
    {'agent_name': 'agent-node-06', 'host_ip': '10.0.1.106', 'status': 'running', 'collect_rate': 1500, 'channel_fill_rate': 61.0, 'last_heartbeat': datetime.now().isoformat()},
]

MEMORY_HOSTS = [
    {'host_ip': '10.0.1.101', 'hostname': 'node-01', 'os_type': 'CentOS 7.9', 'cpu_cores': 8, 'memory_gb': 16.0, 'status': 'online', 'cpu_usage': 32.0, 'memory_usage': 39.0, 'disk_usage': 47.0},
    {'host_ip': '10.0.1.102', 'hostname': 'node-02', 'os_type': 'CentOS 7.9', 'cpu_cores': 8, 'memory_gb': 16.0, 'status': 'online', 'cpu_usage': 58.0, 'memory_usage': 68.0, 'disk_usage': 76.0},
    {'host_ip': '10.0.1.103', 'hostname': 'node-03', 'os_type': 'Ubuntu 20.04', 'cpu_cores': 4, 'memory_gb': 8.0, 'status': 'warning', 'cpu_usage': 89.0, 'memory_usage': 91.0, 'disk_usage': 82.0},
    {'host_ip': '10.0.1.104', 'hostname': 'node-04', 'os_type': 'CentOS 7.9', 'cpu_cores': 8, 'memory_gb': 16.0, 'status': 'offline', 'cpu_usage': 0.0, 'memory_usage': 0.0, 'disk_usage': 0.0},
    {'host_ip': '10.0.1.105', 'hostname': 'node-05', 'os_type': 'Ubuntu 20.04', 'cpu_cores': 4, 'memory_gb': 8.0, 'status': 'online', 'cpu_usage': 22.0, 'memory_usage': 45.0, 'disk_usage': 33.0},
    {'host_ip': '10.0.1.106', 'hostname': 'node-06', 'os_type': 'CentOS 7.9', 'cpu_cores': 16, 'memory_gb': 32.0, 'status': 'online', 'cpu_usage': 15.0, 'memory_usage': 28.0, 'disk_usage': 21.0},
]

MEMORY_ALERTS = [
    {'id': 1, 'agent_name': 'agent-node-03', 'severity': 'warning', 'message': 'Channel 接近满载', 'alert_time': (datetime.now() - timedelta(minutes=2)).isoformat(), 'status': 'active'},
    {'id': 2, 'agent_name': 'agent-node-01', 'severity': 'warning', 'message': '采集速率下降', 'alert_time': (datetime.now() - timedelta(minutes=8)).isoformat(), 'status': 'active'},
    {'id': 3, 'agent_name': 'agent-node-05', 'severity': 'critical', 'message': 'Sink 写入 HDFS 超时', 'alert_time': (datetime.now() - timedelta(minutes=15)).isoformat(), 'status': 'active'},
    {'id': 4, 'agent_name': 'agent-node-02', 'severity': 'info', 'message': '恢复正常', 'alert_time': (datetime.now() - timedelta(minutes=23)).isoformat(), 'status': 'resolved'},
]

MEMORY_SOURCES = [
    {'source_path': '/var/log/syslog', 'events_count': 48230},
    {'source_path': '/app/logs/access.log', 'events_count': 36150},
    {'source_path': 'Kafka-topic-user', 'events_count': 24870},
    {'source_path': '/data/metrics.json', 'events_count': 15620},
    {'source_path': 'JMX-MBean', 'events_count': 8940},
]


def get_agent_status_list():
    return MEMORY_AGENTS


def get_host_resource_list():
    return MEMORY_HOSTS


def get_traffic_metrics_last_24h():
    data = []
    now = datetime.now()
    for i in range(288):
        timestamp = now - timedelta(minutes=288*5 - i*5)
        base = 12000 + int(random.sin(i / 12) * 4000)
        events_in = max(4000, base + random.randint(-2000, 2000))
        events_out = max(3500, int(events_in * (0.95 + random.random() * 0.1)))
        errors = random.randint(0, 10)
        data.append({
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'events_in': events_in,
            'events_out': events_out,
            'errors': errors
        })
    return data


def get_traffic_metrics_by_agent(agent_name, hours=24):
    data = []
    now = datetime.now()
    minutes = hours * 12
    for i in range(minutes):
        timestamp = now - timedelta(minutes=minutes*5 - i*5)
        base = 10000 + int(random.sin(i / 12) * 3000)
        events_in = max(500, base + random.randint(-2000, 2000))
        events_out = max(400, int(events_in * (0.95 + random.random() * 0.1)))
        errors = random.randint(0, 5)
        data.append({
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'events_in': events_in,
            'events_out': events_out,
            'errors': errors
        })
    return data


def get_alert_events(limit=20):
    return MEMORY_ALERTS[:limit]


def get_source_stats_top5():
    return MEMORY_SOURCES


def get_agent_host_mapping():
    return [
        {'agent_name': a['agent_name'], 'host_ip': a['host_ip']}
        for a in MEMORY_AGENTS
    ]


def get_dashboard_summary():
    running_agents = sum(1 for a in MEMORY_AGENTS if a['status'] == 'running')
    collect_rate = sum(a['collect_rate'] for a in MEMORY_AGENTS if a['status'] == 'running')
    avg_channel = sum(a['channel_fill_rate'] for a in MEMORY_AGENTS) / len(MEMORY_AGENTS)
    active_alerts = sum(1 for a in MEMORY_ALERTS if a['status'] == 'active')
    
    return {
        'agent_count': running_agents,
        'collect_rate': collect_rate,
        'error_rate': 0.03,
        'channel_fill_rate': round(avg_channel, 1),
        'alert_count': active_alerts
    }