import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
CORS(app)

FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
USE_MEMORY_STORE = os.getenv('USE_MEMORY_STORE', 'true').lower() == 'true'

if USE_MEMORY_STORE:
    from database import memory_store as crud
else:
    from database.connection import init_database
    from database import crud
    init_database()


@app.route('/api/dashboard/summary', methods=['GET'])
def dashboard_summary():
    try:
        summary = crud.get_dashboard_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/status', methods=['GET'])
def agent_status_list():
    try:
        agents = crud.get_agent_status_list()
        return jsonify({'success': True, 'data': agents})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/<agent_name>/status', methods=['GET'])
def agent_status_detail(agent_name):
    try:
        agents = crud.get_agent_status_list()
        agent = next((a for a in agents if a['agent_name'] == agent_name), None)
        if agent:
            return jsonify({'success': True, 'data': agent})
        return jsonify({'success': False, 'error': 'Agent not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/<agent_name>/traffic', methods=['GET'])
def agent_traffic(agent_name):
    try:
        hours = int(request.args.get('hours', 24))
        traffic = crud.get_traffic_metrics_by_agent(agent_name, hours)
        return jsonify({'success': True, 'data': traffic})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hosts/resources', methods=['GET'])
def host_resources():
    try:
        hosts = crud.get_host_resource_list()
        return jsonify({'success': True, 'data': hosts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/traffic/overview', methods=['GET'])
def traffic_overview():
    try:
        traffic = crud.get_traffic_metrics_last_24h()
        return jsonify({'success': True, 'data': traffic})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/events', methods=['GET'])
def alert_events():
    try:
        limit = int(request.args.get('limit', 20))
        alerts = crud.get_alert_events(limit)
        return jsonify({'success': True, 'data': alerts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/sources/top', methods=['GET'])
def source_top():
    try:
        sources = crud.get_source_stats_top5()
        return jsonify({'success': True, 'data': sources})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'success': True, 'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/api/agent-host-mapping', methods=['GET'])
def agent_host_mapping():
    try:
        mapping = crud.get_agent_host_mapping()
        return jsonify({'success': True, 'data': mapping})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=True)