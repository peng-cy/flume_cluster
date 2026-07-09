from .connection import execute_query, query_with_result
from datetime import datetime


def insert_agent_status(agent_name, host_ip, status, collect_rate, channel_fill_rate, last_heartbeat):
    query = f"""
        INSERT INTO agent_status (agent_name, host_ip, status, collect_rate, channel_fill_rate, last_heartbeat)
        VALUES ('{agent_name}', '{host_ip}', '{status}', {collect_rate}, {channel_fill_rate}, '{last_heartbeat.strftime('%Y-%m-%d %H:%M:%S')}')
    """
    execute_query(query)


def insert_host_resource(host_ip, hostname, os_type, cpu_cores, memory_gb, status, cpu_usage, memory_usage, disk_usage):
    query = f"""
        INSERT INTO host_resource (host_ip, hostname, os_type, cpu_cores, memory_gb, status, cpu_usage, memory_usage, disk_usage)
        VALUES ('{host_ip}', '{hostname}', '{os_type}', {cpu_cores}, {memory_gb}, '{status}', {cpu_usage}, {memory_usage}, {disk_usage})
    """
    execute_query(query)


def insert_traffic_metrics(timestamp, agent_name, events_in, events_out, errors):
    query = f"""
        INSERT INTO traffic_metrics (timestamp, agent_name, events_in, events_out, errors)
        VALUES ('{timestamp.strftime('%Y-%m-%d %H:%M:%S')}', '{agent_name}', {events_in}, {events_out}, {errors})
    """
    execute_query(query)


def batch_insert_traffic_metrics(data):
    values = []
    for row in data:
        timestamp, agent_name, events_in, events_out, errors = row
        values.append(f"('{timestamp.strftime('%Y-%m-%d %H:%M:%S')}', '{agent_name}', {events_in}, {events_out}, {errors})")
    
    query = f"""
        INSERT INTO traffic_metrics (timestamp, agent_name, events_in, events_out, errors)
        VALUES {', '.join(values)}
    """
    execute_query(query)


def insert_alert_event(alert_id, agent_name, severity, message, alert_time):
    query = f"""
        INSERT INTO alert_events (id, agent_name, severity, message, alert_time)
        VALUES ({alert_id}, '{agent_name}', '{severity}', '{message}', '{alert_time.strftime('%Y-%m-%d %H:%M:%S')}')
    """
    execute_query(query)


def insert_source_stats(source_path, agent_name, events_count):
    query = f"""
        INSERT INTO source_stats (source_path, agent_name, events_count)
        VALUES ('{source_path}', '{agent_name}', {events_count})
    """
    execute_query(query)


def insert_agent_host_mapping(agent_name, host_ip):
    query = f"""
        INSERT INTO agent_host_mapping (agent_name, host_ip)
        VALUES ('{agent_name}', '{host_ip}')
    """
    execute_query(query)


def get_agent_status_list():
    result = query_with_result("""
        SELECT DISTINCT ON (agent_name)
            agent_name, host_ip, status, collect_rate, channel_fill_rate, last_heartbeat
        FROM agent_status
        ORDER BY agent_name, update_time DESC
    """)
    rows = result.get('rows', [])
    return [
        {
            'agent_name': row[0],
            'host_ip': row[1],
            'status': row[2],
            'collect_rate': int(row[3]),
            'channel_fill_rate': float(row[4]),
            'last_heartbeat': row[5]
        }
        for row in rows
    ]


def get_host_resource_list():
    result = query_with_result("""
        SELECT DISTINCT ON (host_ip)
            host_ip, hostname, os_type, cpu_cores, memory_gb, status, cpu_usage, memory_usage, disk_usage
        FROM host_resource
        ORDER BY host_ip, update_time DESC
    """)
    rows = result.get('rows', [])
    return [
        {
            'host_ip': row[0],
            'hostname': row[1],
            'os_type': row[2],
            'cpu_cores': int(row[3]),
            'memory_gb': float(row[4]),
            'status': row[5],
            'cpu_usage': float(row[6]),
            'memory_usage': float(row[7]),
            'disk_usage': float(row[8])
        }
        for row in rows
    ]


def get_traffic_metrics_last_24h():
    result = query_with_result("""
        SELECT 
            timestamp,
            sum(events_in) as total_events_in,
            sum(events_out) as total_events_out,
            sum(errors) as total_errors
        FROM traffic_metrics
        WHERE timestamp >= now() - INTERVAL 24 HOUR
        GROUP BY timestamp
        ORDER BY timestamp
    """)
    rows = result.get('rows', [])
    return [
        {
            'timestamp': row[0],
            'events_in': int(row[1]),
            'events_out': int(row[2]),
            'errors': int(row[3])
        }
        for row in rows
    ]


def get_traffic_metrics_by_agent(agent_name, hours=24):
    result = query_with_result(f"""
        SELECT 
            timestamp,
            events_in,
            events_out,
            errors
        FROM traffic_metrics
        WHERE agent_name = '{agent_name}' AND timestamp >= now() - INTERVAL {hours} HOUR
        ORDER BY timestamp
    """)
    rows = result.get('rows', [])
    return [
        {
            'timestamp': row[0],
            'events_in': int(row[1]),
            'events_out': int(row[2]),
            'errors': int(row[3])
        }
        for row in rows
    ]


def get_alert_events(limit=20):
    result = query_with_result(f"""
        SELECT id, agent_name, severity, message, alert_time, status
        FROM alert_events
        ORDER BY alert_time DESC
        LIMIT {limit}
    """)
    rows = result.get('rows', [])
    return [
        {
            'id': int(row[0]),
            'agent_name': row[1],
            'severity': row[2],
            'message': row[3],
            'alert_time': row[4],
            'status': row[5]
        }
        for row in rows
    ]


def get_source_stats_top5():
    result = query_with_result("""
        SELECT source_path, sum(events_count) as total_events
        FROM source_stats
        WHERE update_time >= now() - INTERVAL 24 HOUR
        GROUP BY source_path
        ORDER BY total_events DESC
        LIMIT 5
    """)
    rows = result.get('rows', [])
    return [
        {
            'source_path': row[0],
            'events_count': int(row[1])
        }
        for row in rows
    ]


def get_agent_host_mapping():
    result = query_with_result("SELECT agent_name, host_ip FROM agent_host_mapping")
    rows = result.get('rows', [])
    return [
        {
            'agent_name': row[0],
            'host_ip': row[1]
        }
        for row in rows
    ]


def get_dashboard_summary():
    result = query_with_result("SELECT COUNT(DISTINCT agent_name) FROM agent_status WHERE status = 'running'")
    rows = result.get('rows', [])
    agent_count = int(rows[0][0]) if rows else 0
    
    recent_traffic = query_with_result("""
        SELECT sum(events_in) as total_in, sum(errors) as total_errors
        FROM traffic_metrics
        WHERE timestamp >= now() - INTERVAL 5 MINUTE
    """)
    rows = recent_traffic.get('rows', [])
    total_in = int(rows[0][0]) if rows else 0
    total_errors = int(rows[0][1]) if rows else 0
    
    channel_avg = query_with_result("""
        SELECT avg(channel_fill_rate) FROM agent_status 
        WHERE update_time >= now() - INTERVAL 5 MINUTE
    """)
    rows = channel_avg.get('rows', [])
    channel_fill_rate = float(rows[0][0]) if rows and rows[0][0] else 0
    
    alert_count_result = query_with_result("""
        SELECT COUNT(*) FROM alert_events WHERE status = 'active'
    """)
    rows = alert_count_result.get('rows', [])
    alert_count = int(rows[0][0]) if rows else 0
    
    error_rate = (total_errors / total_in * 100) if total_in > 0 else 0
    
    return {
        'agent_count': agent_count,
        'collect_rate': total_in // 300,
        'error_rate': round(error_rate, 2),
        'channel_fill_rate': round(channel_fill_rate, 1),
        'alert_count': alert_count
    }