import random
import time
from flask import Flask, jsonify
from lablog import get_logger

log = get_logger('backend')
app = Flask(__name__)


@app.route('/price/<item>')
def price(item):
    delay = random.choice([0.05, 0.05, 0.05, 1.5])
    time.sleep(delay)
    if random.random() < 0.15:
        log('db timeout', item=item, delay=delay)
        return jsonify(error='db timeout'), 500
    log('price ok', item=item, delay=delay)
    return jsonify(item=item, price=42)


app.run(port=5001)