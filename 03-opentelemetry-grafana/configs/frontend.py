import requests
from flask import Flask, jsonify
from lablog import get_logger

log = get_logger('frontend')
app = Flask(__name__)


@app.route('/checkout/<item>')
def checkout(item):
    r = requests.get(f'http://localhost:5001/price/{item}', timeout=5)
    log('checkout', item=item, status=r.status_code)
    return jsonify(status=r.status_code), r.status_code


app.run(port=5000)