import sys
import os
import time
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import init_database
from database import crud

init_database()

AGENTS = [
    'agent-node-01',
    'agent-node-02',
    'agent-node-03',
    'agent-node-04',
    'agent-node-05',
    'agent-node-06',
    'agent-node-07',
    'agent-node-08',
]

HOSTS = [
    ('10.0.1.101', 'node-01', 'CentOS 7.9', 8, 16.0),
    ('10.0.1.102', 'node-02', 'CentOS 7.9', 8, 16.0),
    ('10.0.1.103', 'node-03', 'Ubuntu 20.04', 4, 8.0),
    ('10.0.1.104', 'node-04', 'CentOS 7.9', 8, 16.0),
    ('10.0.1.105', 'node-05', 'Ubuntu 20.04', 4, 8.0),
    ('10.0.1.106', 'node-06', 'CentOS 7.9', 16, 32.0),
]

AGENT_HOST_MAP = {
    'agent-node-01': '10.0.1.101',
    'agent-node-02': '10.0.1.102',
    'agent-node-03': '10.0.1.103',
    'agent-node-04': '10.0.1.104',
    'agent-node-05': '10.0.1.105',
    'agent-node-06': '10.0.1.106',
    'agent-node-07': '10.0.1.106',
    'agent-node-08': '10.0.1.106',
}

def update_agent_status():
    now = datetime.now()
    for agent_name in AGENTS:
        host_ip = AGENT_HOST_MAP.get(agent_name, '10.0.1.101')
        
        status_weights = [0.85, 0.10, 0.05]
        status = random.choices(['running', 'stopped', 'warning'], weights=status_weights)[0]
        
        if status == 'running':
            collect_rate = random.randint(800, 4000)
            channel_fill_rate = random.uniform(20, 95)
        elif status == 'warning':
            collect_rate = random.randint(200, 600)
            channel_fill_rate = random.uniform(85, 99)
        else:
            collect_rate = 0
            channel_fill_rate = 0
        
        heartbeat_offset = random.randint(0, 120) if status == 'running' else random.randint(300, 600)
        last_heartbeat = now - timedelta(seconds=heartbeat_offset)
        
        crud.insert_agent_status(
            agent_name, host_ip, status,
            collect_rate, channel_fill_rate, last_heartbeat
        )

def update_host_resources():
    for host_ip, hostname, os_type, cpu_cores, memory_gb in HOSTS:
        status_weights = [0.90, 0.08, 0.02]
        status = random.choices(['online', 'warning', 'offline'], weights=status_weights)[0]
        
        if status == 'online':
            cpu_usage = random.uniform(10, 70)
            memory_usage = random.uniform(20, 80)
            disk_usage = random.uniform(30, 85)
        elif status == 'warning':
            cpu_usage = random.uniform(80, 98)
            memory_usage = random.uniform(85, 98)
            disk_usage = random.uniform(85, 98)
        else:
            cpu_usage = 0
            memory_usage = 0
            disk_usage = 0
        
        crud.insert_host_resource(
            host_ip, hostname, os_type,
            cpu_cores, memory_gb, status,
            cpu_usage, memory_usage, disk_usage
        )

def update_traffic_metrics():
    now = datetime.now()
    data = []
    for agent_name in AGENTS:
        status = random.choices(['running', 'stopped'], weights=[0.9, 0.1])[0]
        
        if status == 'running':
            base = 10000 + int(random.sin(time.time() / 600) * 3000)
            events_in = max(500, base + random.randint(-2000, 2000))
            events_out = max(400, int(events_in * (0.95 + random.random() * 0.1)))
            errors = random.randint(0, 5)
            data.append((now, agent_name, events_in, events_out, errors))
        else:
            data.append((now, agent_name, 0, 0, 0))
    
    crud.batch_insert_traffic_metrics(data)

def update_source_stats():
    sources = [
        '/var/log/syslog',
        '/app/logs/access.log',
        'Kafka-topic-user',
        '/data/metrics.json',
        'JMX-MBean',
    ]
    for source in sources:
        for agent_name in AGENTS[:4]:
            events_count = random.randint(100, 500)
            crud.insert_source_stats(source, agent_name, events_count)

def run_collector(interval=5):
    print(f"Starting data collector with interval {interval}s...")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            start_time = time.time()
            
            update_agent_status()
            update_host_resources()
            update_traffic_metrics()
            update_source_stats()
            
            elapsed = time.time() - start_time
            sleep_time = max(0, interval - elapsed)
            
            print(f"Data updated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            time.sleep(sleep_time)
            
    except KeyboardInterrupt:
        print("\nData collector stopped")

if __name__ == '__main__':
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    run_collector(interval)