from flask import Flask, jsonify, request
from datetime import datetime
import logging, os
from logging.handlers import RotatingFileHandler

app = Flask(__name__)

# -----------------------------------------------------------------------------
# Logging setup (rotating file)
# -----------------------------------------------------------------------------
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "api.log")
os.makedirs(LOG_DIR, exist_ok=True)

handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
handler.setFormatter(formatter)

app.logger.setLevel(logging.INFO)
app.logger.addHandler(handler)

@app.before_request
def log_request():
    app.logger.info(
        f"REQ ip={request.remote_addr} method={request.method} path={request.path} ua='{request.headers.get('User-Agent','-')}'"
    )

@app.after_request
def log_response(resp):
    app.logger.info(
        f"RES status={resp.status_code} method={request.method} path={request.path}"
    )
    return resp

@app.errorhandler(Exception)
def log_exception(e):
    # Logs full stacktrace
    app.logger.exception(f"ERR {request.method} {request.path}: {e}")
    return jsonify(error="internal server error"), 500


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------
@app.get("/health")
def health():
    return jsonify(status="ok", message="Secure API is running")

@app.get("/logs")
def get_logs():
    """
    Returns the last N lines from the log file.
    NOTE: Public for now; later we will protect with JWT/role.
    Usage: /logs?tail=50
    """
    tail = request.args.get("tail", default=50, type=int)
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()[-tail:]
        return jsonify(recent_logs=[line.rstrip("\n") for line in lines])
    except FileNotFoundError:
        return jsonify(recent_logs=[])


# -----------------------------------------------------------------------------
# Entry point (HTTPS with self-signed cert generated on the fly)
# Requires 'cryptography' (you installed it) OR switch to ("cert.pem","key.pem")
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # Option 1: adhoc (works for localhost dev; requires 'cryptography')
    app.run(host="127.0.0.1", port=5000, ssl_context="adhoc")

    # Option 2: persistent certs (uncomment if you created cert.pem/key.pem)
    # app.run(host="127.0.0.1", port=5000, ssl_context=("cert.pem", "key.pem"))
