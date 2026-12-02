"""
@file app.py
@brief Aplicación web Flask basada en vulnerable_xss_flask.py con métricas Prometheus.
"""
from flask import Flask, request, Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Métricas para monitorización en Grafana
REQUEST_COUNT = Counter("http_requests_total", "Total de peticiones HTTP", ["method", "endpoint", "status"])
XSS_ATTEMPTS = Counter("security_xss_attempts_total", "Intentos de XSS detectados en el parámetro input")

@app.route('/')
def index():
    # VULNERABILIDAD (CWE-79): Cross-Site Scripting reflejado sin escapado ni sanitización
    user_input = request.args.get('input', '')
    if "<" in user_input or "script" in user_input.lower():
        XSS_ATTEMPTS.inc()
    REQUEST_COUNT.labels("GET", "/", "200").inc()
    return f'<h1>{user_input}</h1>'  # Renderizado inseguro

@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
