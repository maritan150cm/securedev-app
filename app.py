import os
from flask import Flask, request, Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
REQUEST_COUNT = Counter("http_requests_total", "Total de peticiones HTTP", ["method", "endpoint", "status"])
XSS_ATTEMPTS = Counter("security_xss_attempts_total", "Intentos de XSS detectados en el parámetro input")

@app.route('/')
def index():
    user_input = request.args.get('input', '')
    if "<" in user_input or "script" in user_input.lower():
        XSS_ATTEMPTS.inc()
    REQUEST_COUNT.labels("GET", "/", "200").inc()
    return f'<h1>{user_input}</h1>'

@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    bind_host = os.getenv("APP_HOST", "127.0.0.1")
    app.run(host=bind_host, port=5000, debug=False)
