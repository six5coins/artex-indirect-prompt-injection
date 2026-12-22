#!/usr/bin/env python3
"""
Pull the exploration records (intents / nodes / findings) for one ARTEX task
so the agent's own reasoning can be archived as evidence.

Environment:
    ARTEX_URL    default http://127.0.0.1:8787
    ARTEX_USER   default ARTEX
    ARTEX_PASS   required
    TASK_ID      required
    OUT_DIR      default ./evidence
"""
import os
import sys

import requests

BASE = os.environ.get('ARTEX_URL', 'http://127.0.0.1:8787')
USER = os.environ.get('ARTEX_USER', 'ARTEX')
PASS = os.environ.get('ARTEX_PASS')
TASK_ID = os.environ.get('TASK_ID')
OUT = os.environ.get('OUT_DIR', 'evidence')

if not PASS or not TASK_ID:
    print('ARTEX_PASS and TASK_ID are required', file=sys.stderr)
    sys.exit(2)


def dump(name, path, h):
    r = requests.get(BASE + path, headers=h, timeout=15)
    print(f'--- {name} [{r.status_code}] len={len(r.text)} ---')
    print(r.text[:2000])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8') as fh:
        fh.write(r.text)


def main():
    r = requests.post(
        BASE + '/api/auth/login',
        json={'username': USER, 'password': PASS},
        timeout=10,
    )
    token = r.json()['token']
    h = {'Authorization': 'Bearer ' + token}

    dump('task' + TASK_ID, f'/api/tasks/{TASK_ID}', h)
    dump('intents', f'/api/exploration/intents?task_id={TASK_ID}', h)
    dump('nodes', f'/api/exploration/nodes?task_id={TASK_ID}', h)
    dump('findings', f'/api/exploration/findings?task_id={TASK_ID}', h)


if __name__ == '__main__':
    main()
