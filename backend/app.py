import os
from flask import Flask, jsonify
from flask_cors import CORS
import redis

app = Flask(__name__)
CORS(app)

APP_VERSION = os.getenv("APP_VERSION", "v1")
REDIS_HOST = os.getenv("REDIS_HOST", "redis-service")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

def get_redis_client():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True, socket_connect_timeout=2)

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "version": APP_VERSION}), 200

@app.route("/ready")
def ready():
    return jsonify({"status": "ready", "version": APP_VERSION}), 200

@app.route("/api/info")
def info():
    visits = "Redis unavailable (check pod)"
    try:
        r = get_redis_client()
        visits = r.incr("page_visits")
    except Exception:
        pass
    return jsonify({
        "message": "Hello from AKS Microservices!",
        "version": APP_VERSION,
        "visits": visits
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
