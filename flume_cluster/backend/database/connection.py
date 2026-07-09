import os
import requests
from dotenv import load_dotenv

load_dotenv()

CLICKHOUSE_HOST = os.getenv('CLICKHOUSE_HOST', 'localhost')
CLICKHOUSE_PORT = int(os.getenv('CLICKHOUSE_PORT', 8123))
CLICKHOUSE_USER = os.getenv('CLICKHOUSE_USER', 'default')
CLICKHOUSE_PASSWORD = os.getenv('CLICKHOUSE_PASSWORD', '')
CLICKHOUSE_DATABASE = os.getenv('CLICKHOUSE_DATABASE', 'flume_monitor')

BASE_URL = f"http://{CLICKHOUSE_HOST}:{CLICKHOUSE_PORT}"


def execute_query(query, params=None, database=None):
    db = database or CLICKHOUSE_DATABASE
    url = f"{BASE_URL}/?database={db}"
    
    data = query
    if params:
        data += "\n" + "\n".join(f"-- {k}={v}" for k, v in enumerate(params))
    
    auth = (CLICKHOUSE_USER, CLICKHOUSE_PASSWORD) if CLICKHOUSE_USER else None
    
    try:
        response = requests.post(url, data=data, auth=auth)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"Query failed: {e}")
        print(f"Query: {query}")
        return None


def query_with_result(query, database=None):
    db = database or CLICKHOUSE_DATABASE
    url = f"{BASE_URL}/?database={db}&query="
    
    auth = (CLICKHOUSE_USER, CLICKHOUSE_PASSWORD) if CLICKHOUSE_USER else None
    
    try:
        response = requests.get(url + query, auth=auth)
        response.raise_for_status()
        lines = response.text.strip().split('\n')
        
        if not lines:
            return []
        
        headers = lines[0].split('\t')
        rows = []
        for line in lines[1:]:
            if line.strip():
                rows.append(line.split('\t'))
        
        return {'headers': headers, 'rows': rows}
    except requests.exceptions.RequestException as e:
        print(f"Query failed: {e}")
        print(f"Query: {query}")
        return {'headers': [], 'rows': []}


def init_database():
    execute_query(f"CREATE DATABASE IF NOT EXISTS {CLICKHOUSE_DATABASE}")
    create_tables()


def create_tables():
    execute_query("""
        CREATE TABLE IF NOT EXISTS agent_status (
            agent_name String,
            host_ip String,
            status String,
            collect_rate Int64,
            channel_fill_rate Float64,
            last_heartbeat DateTime,
            update_time DateTime DEFAULT now()
        ) ENGINE = MergeTree()
        ORDER BY (agent_name, update_time)
        TTL update_time + INTERVAL 7 DAY
    """)

    execute_query("""
        CREATE TABLE IF NOT EXISTS host_resource (
            host_ip String,
            hostname String,
            os_type String,
            cpu_cores Int32,
            memory_gb Float64,
            status String,
            cpu_usage Float64,
            memory_usage Float64,
            disk_usage Float64,
            update_time DateTime DEFAULT now()
        ) ENGINE = MergeTree()
        ORDER BY (host_ip, update_time)
        TTL update_time + INTERVAL 7 DAY
    """)

    execute_query("""
        CREATE TABLE IF NOT EXISTS traffic_metrics (
            timestamp DateTime,
            agent_name String,
            events_in Int64,
            events_out Int64,
            errors Int64
        ) ENGINE = MergeTree()
        ORDER BY (timestamp, agent_name)
        TTL timestamp + INTERVAL 7 DAY
    """)

    execute_query("""
        CREATE TABLE IF NOT EXISTS alert_events (
            id UInt64,
            agent_name String,
            severity String,
            message String,
            alert_time DateTime,
            status String DEFAULT 'active',
            ack_time DateTime DEFAULT NULL
        ) ENGINE = MergeTree()
        ORDER BY (alert_time, id)
        TTL alert_time + INTERVAL 30 DAY
    """)

    execute_query("""
        CREATE TABLE IF NOT EXISTS source_stats (
            source_path String,
            agent_name String,
            events_count Int64,
            update_time DateTime DEFAULT now()
        ) ENGINE = MergeTree()
        ORDER BY (source_path, agent_name)
        TTL update_time + INTERVAL 7 DAY
    """)

    execute_query("""
        CREATE TABLE IF NOT EXISTS agent_host_mapping (
            agent_name String,
            host_ip String
        ) ENGINE = MergeTree()
        ORDER BY (agent_name, host_ip)
    """)

    print("Database tables created successfully")


if __name__ == "__main__":
    init_database()