import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
import random
from database.connection import init_database
from database import crud

init_database()

agents = [
    ('agent-node-01', '10.0.1.101', 'running'),
    ('agent-node-02', '10.0.1.102', 'running'),
    ('agent-node-03', '10.0.1.103', 'running'),
    ('agent-node-04', '10.0.1.104', 'running'),
    ('agent-node-05', '10.0.1.105', 'running'),
    ('agent-node-06', '10.0.1.106', 'running'),
    ('agent-node-07', '10.0.1.107', 'stopped'),
    ('agent-node-08', '10.0.1.108', 'running'),
]

hosts = [
    ('10.0.1.101', 'node-01', 'CentOS 7.9', 8, 16.0, 'online', 32, 39, 47),
    ('10.0.1.102', 'node-02', 'CentOS 7.9', 8, 16.0, 'online', 58, 68, 76),
    ('10.0.1.103', 'node-03', 'Ubuntu 20.04', 4, 8.0, 'warning', 89, 91, 82),
    ('10.0.1.104', 'node-04', 'CentOS 7.9', 8, 16.0, 'offline', 0, 0, 0),
    ('10.0.1.105', 'node-05', 'Ubuntu 20.04', 4, 8.0, 'online', 22, 45, 33),
    ('10.0.1.106', 'node-06', 'CentOS 7.9', 16, 32.0, 'online', 15, 28, 21),
]

sources = [
    '/var/log/syslog',
    '/app/logs/access.log',
    'Kafka-topic-user',
    '/data/metrics.json',
    'JMX-MBean',
]

def init_agent_host_mapping():
    mappings = [
        ('agent-node-01', '10.0.1.101'),
        ('agent-node-02', '10.0.1.102'),
        ('agent-node-03', '10.0.1.103'),
        ('agent-node-04', '10.0.1.104'),
        ('agent-node-05', '10.0.1.105'),
        ('agent-node-06', '10.0.1.106'),
        ('agent-node-07', '10.0.1.106'),
        ('agent-node-08', '10.0.1.106'),
    ]
    for agent_name, host_ip in mappings:
        crud.insert_agent_host_mapping(agent_name, host_ip)
    print("Agent-host mappings initialized")

def init_agent_status():
    now = datetime.now()
    for agent_name, host_ip, status in agents:
        collect_rate = random.randint(800, 4000) if status == 'running' else 0
        channel_fill_rate = random.uniform(20, 95) if status == 'running' else 0
        heartbeat_offset = random.randint(0, 300)
        last_heartbeat = now - timedelta(seconds=heartbeat_offset)
        
        crud.insert_agent_status(
            agent_name, host_ip, status,
            collect_rate, channel_fill_rate, last_heartbeat
        )
    print("Agent status initialized")

def init_host_resources():
    for host_ip, hostname, os_type, cpu_cores, memory_gb, status, cpu, mem, disk in hosts:
        crud.insert_host_resource(
            host_ip, hostname, os_type,
            cpu_cores, memory_gb, status,
            cpu, mem, disk
        )
    print("Host resources initialized")

def init_traffic_metrics():
    now = datetime.now()
    data = []
    for agent_name, _, _ in agents:
        for i in range(288):
            timestamp = now - timedelta(minutes=288*5 - i*5)
            base = 10000 + random.randint(-3000, 3000)
            events_in = max(500, base)
            events_out = max(400, int(events_in * (0.95 + random.random() * 0.1)))
            errors = random.randint(0, 10)
            data.append((timestamp, agent_name, events_in, events_out, errors))
    
    crud.batch_insert_traffic_metrics(data)
    print("Traffic metrics initialized")

def init_alert_events():
    now = datetime.now()
    alerts = [
        (1, 'agent-node-03', 'warning', 'Channel 接近满载', now - timedelta(minutes=2)),
        (2, 'agent-node-01', 'warning', '采集速率下降', now - timedelta(minutes=8)),
        (3, 'agent-node-05', 'critical', 'Sink 写入 HDFS 超时', now - timedelta(minutes=15)),
        (4, 'agent-node-02', 'info', '恢复正常', now - timedelta(minutes=23)),
        (5, 'agent-node-04', 'critical', 'Agent 离线', now - timedelta(minutes=45)),
        (6, 'agent-node-06', 'warning', 'CPU 使用率过高', now - timedelta(minutes=60)),
    ]
    for alert_id, agent_name, severity, message, alert_time in alerts:
        crud.insert_alert_event(alert_id, agent_name, severity, message, alert_time)
    print("Alert events initialized")

def init_source_stats():
    for source in sources:
        for agent_name, _, _ in agents[:4]:
            events_count = random.randint(5000, 50000)
            crud.insert_source_stats(source, agent_name, events_count)
    print("Source stats initialized")

if __name__ == '__main__':
    init_agent_host_mapping()
    init_agent_status()
    init_host_resources()
    init_traffic_metrics()
    init_alert_events()
    init_source_stats()
    print("All test data initialized successfully")