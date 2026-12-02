"""
@file app.py
@brief Aplicación web Flask mitigada contra XSS Reflejado (CWE-79) y bind inseguro (CWE-605).
"""
import os
from flask import Flask, request, Response
from markupsafe import escape
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUEST_COUNT = Counter("http_requests_total", "Total de peticiones HTTP", ["method", "endpoint", "status"])
XSS_ATTEMPTS = Counter("security_xss_attempts_total", "Intentos de XSS bloqueados en el parámetro input")

@app.after_request
def add_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response

@app.route('/')
def index():
    raw_input = request.args.get('input', '')
    if "<" in raw_input or "script" in raw_input.lower():
        XSS_ATTEMPTS.inc()
    # MITIGACIÓN CWE-79: Escapado de caracteres especiales HTML
    safe_input = escape(raw_input)
    REQUEST_COUNT.labels("GET", "/", "200").inc()
    return f'<h1>{safe_input}</h1>'

@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    # MITIGACIÓN CWE-605 (Bandit B104): Host configurable por entorno con valor seguro por defecto
    bind_host = os.getenv("APP_HOST", "127.0.0.1")
    app.run(host=bind_host, port=5000, debug=False)
