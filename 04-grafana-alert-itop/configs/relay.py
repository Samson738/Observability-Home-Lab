import json
import os
import re

import requests
from flask import Flask, request, jsonify

ITOP = os.environ['ITOP_URL'].rstrip('/')
REST = ITOP + '/webservices/rest.php'
USER = os.environ['ITOP_USER']
PASSWORD = os.environ['ITOP_PASS']
ORG = os.environ['ITOP_ORG']
TOKEN = os.environ['RELAY_TOKEN']
CLASS = os.environ.get('ITOP_CLASS', 'Incident')
LOG_FIELD = os.environ.get('ITOP_LOG_FIELD', 'private_log')
FORM_AUTH = os.environ.get('ITOP_AUTH') == 'post'

OPEN_QUERY = "SELECT {cls} WHERE title = '{title}' AND status != 'resolved' AND status != 'closed'"

app = Flask(__name__)


def itop(payload):
    data = {'json_data': json.dumps(payload)}
    auth = (USER, PASSWORD)
    if FORM_AUTH:
        data.update(auth_user=USER, auth_pwd=PASSWORD)
        auth = None
    reply = requests.post(REST, params={'version': '1.3'}, data=data, auth=auth, timeout=15)
    reply.raise_for_status()
    body = reply.json()
    if body.get('code') != 0:
        raise RuntimeError('iTop error %s: %s' % (body.get('code'), body.get('message')))
    return body


def clean(text):
    return re.sub(r'[^A-Za-z0-9 _.:/@-]', '-', str(text))[:80]


@app.post('/alert')
def alert():
    if request.args.get('token') != TOKEN:
        return jsonify(error='forbidden'), 403
    payload = request.get_json(force=True)
    firing = [a for a in payload.get('alerts', []) if a.get('status') == 'firing']
    if not firing:
        return jsonify(action='ignored')  # Grafana also posts when an alert clears
    labels = firing[0].get('labels', {})
    name = clean(labels.get('alertname', 'unnamed-alert'))
    host = clean(labels.get('service_name', 'unknown-service'))
    row = {**labels, 'values': firing[0].get('values')}
    link = firing[0].get('generatorURL', '')
    title = f'[LAB] {name} on {host}'

    found = itop({'operation': 'core/get', 'class': CLASS,
                  'key': OPEN_QUERY.format(cls=CLASS, title=title),
                  'output_fields': 'id, ref'})
    if found.get('objects'):
        inc = next(iter(found['objects'].values()))
        itop({'operation': 'core/update', 'class': CLASS, 'key': inc['key'],
              'comment': 'Alert fired again',
              'fields': {LOG_FIELD: f'Alert fired again: {row}'},
              'output_fields': 'id, ref'})
        return jsonify(action='updated', ref=inc['fields']['ref'])

    created = itop({'operation': 'core/create', 'class': CLASS,
                    'comment': 'Opened by the alert relay',
                    'fields': {'org_id': {'name': ORG},
                               'caller_id': {'name': 'Relay', 'first_name': 'Splunk'},
                               'title': title, 'description': f'{row} {link}',
                               'impact': '2', 'urgency': '2', 'origin': 'monitoring'},
                    'output_fields': 'id, ref'})
    inc = next(iter(created['objects'].values()))
    return jsonify(action='created', ref=inc['fields']['ref'])


app.run(host='0.0.0.0', port=8080)