import json
import logging
from opentelemetry import trace


def get_logger(service):
    lg = logging.getLogger(service)
    lg.setLevel(logging.INFO)
    lg.addHandler(logging.FileHandler(f'/var/log/labapp/{service}.log'))

    def log(msg, **fields):
        ctx = trace.get_current_span().get_span_context()
        lg.info(json.dumps({'service': service, 'msg': msg,
                            'trace_id': format(ctx.trace_id, '032x'), **fields}))
    return log