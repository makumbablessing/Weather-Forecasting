"""
Skye Weather Dashboard — Python Flask Backend
Securely proxies OpenWeatherMap API requests so your API key stays hidden.

Install:  pip install flask requests flask-cors
Run:      python app.py
API Base: http://localhost:5000/api/
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

# ── CONFIG ─────────────────────────────────────────────────────────────
# Store your key in an environment variable (recommended) or paste it here.
# To set env var: export OWM_API_KEY=your_key_here (Mac/Linux)
#                 set OWM_API_KEY=your_key_here     (Windows)
OWM_API_KEY = os.environ.get('OWM_API_KEY', 'YOUR_API_KEY_HERE')
OWM_BASE    = 'https://api.openweathermap.org/data/2.5'

def owm_get(endpoint: str, params: dict):
    """Make a proxied request to OpenWeatherMap."""
    params['appid'] = OWM_API_KEY
    try:
        resp = requests.get(f"{OWM_BASE}/{endpoint}", params=params, timeout=8)
        resp.raise_for_status()
        return resp.json(), resp.status_code
    except requests.exceptions.HTTPError as e:
        return {'error': str(e), 'detail': resp.text}, resp.status_code
    except requests.exceptions.RequestException as e:
        return {'error': 'Network error', 'detail': str(e)}, 503

# ── ROUTES ─────────────────────────────────────────────────────────────

@app.route('/api/weather/current')
def current_weather():
    """
    GET /api/weather/current?city=Nairobi&units=metric
    Returns current weather for a city.
    """
    city  = request.args.get('city', '').strip()
    units = request.args.get('units', 'metric')
    if not city:
        return jsonify({'error': 'city parameter is required'}), 400
    data, code = owm_get('weather', {'q': city, 'units': units})
    return jsonify(data), code


@app.route('/api/weather/forecast')
def forecast():
    """
    GET /api/weather/forecast?city=Nairobi&units=metric
    Returns 5-day / 3-hour forecast.
    """
    city  = request.args.get('city', '').strip()
    units = request.args.get('units', 'metric')
    if not city:
        return jsonify({'error': 'city parameter is required'}), 400
    data, code = owm_get('forecast', {'q': city, 'units': units, 'cnt': 40})
    return jsonify(data), code


@app.route('/api/weather/coords')
def weather_by_coords():
    """
    GET /api/weather/coords?lat=-1.286&lon=36.817&units=metric
    Returns current weather by coordinates (useful for browser geolocation).
    """
    lat   = request.args.get('lat')
    lon   = request.args.get('lon')
    units = request.args.get('units', 'metric')
    if not lat or not lon:
        return jsonify({'error': 'lat and lon are required'}), 400
    data, code = owm_get('weather', {'lat': lat, 'lon': lon, 'units': units})
    return jsonify(data), code


@app.route('/api/weather/full')
def full_weather():
    """
    GET /api/weather/full?city=Nairobi&units=metric
    Returns both current + forecast in a single request (reduces frontend calls).
    """
    city  = request.args.get('city', '').strip()
    units = request.args.get('units', 'metric')
    if not city:
        return jsonify({'error': 'city parameter is required'}), 400

    current,  c1 = owm_get('weather',  {'q': city, 'units': units})
    forecast_, c2 = owm_get('forecast', {'q': city, 'units': units, 'cnt': 40})

    if c1 != 200:
        return jsonify(current), c1

    return jsonify({
        'current':  current,
        'forecast': forecast_
    }), 200


@app.route('/')
def index():
    return jsonify({
        'name':      'Skye Weather API',
        'version':   '1.0',
        'endpoints': [
            '/api/weather/current?city=<city>&units=metric|imperial',
            '/api/weather/forecast?city=<city>&units=metric|imperial',
            '/api/weather/coords?lat=<lat>&lon=<lon>&units=metric|imperial',
            '/api/weather/full?city=<city>&units=metric|imperial',
        ]
    })


# ── RUN ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if OWM_API_KEY == 'YOUR_API_KEY_HERE':
        print("\n⚠️  WARNING: Set your OpenWeatherMap API key!")
        print("   Option 1: export OWM_API_KEY=your_key")
        print("   Option 2: Edit line 20 in this file\n")
    app.run(debug=True, port=5000)