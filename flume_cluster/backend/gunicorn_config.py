import multiprocessing
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

bind = "0.0.0.0:5000"
workers = min(multiprocessing.cpu_count() * 2 + 1, 8)
worker_class = "gevent"
worker_connections = 1000
timeout = 30
keepalive = 5

backlog = 2048

accesslog = os.path.join(BASE_DIR, "logs", "access.log")
errorlog = os.path.join(BASE_DIR, "logs", "error.log")
loglevel = "info"

pidfile = os.path.join(BASE_DIR, "logs", "gunicorn.pid")

daemon = False

preload_app = True

max_requests = 1000
max_requests_jitter = 100