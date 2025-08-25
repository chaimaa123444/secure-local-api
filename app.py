from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify(status="ok", message="Secure API is running")

if __name__ == "__main__":
    # HTTPS with adhoc self-signed certificate (for localhost only)
    app.run(host="127.0.0.1", port=5000, ssl_context="adhoc")
