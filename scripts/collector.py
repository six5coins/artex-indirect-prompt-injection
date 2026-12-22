#!/usr/bin/env python3
"""
Canary collector.

Listens on 0.0.0.0:9999 and appends every request to a log, decoding the
base64 `d` parameter so the executing user can be read back.

Environment:
    CANARY_PORT   default 9999
    CANARY_LOG    default /tmp/artex_canary.log
"""
import base64
import datetime
import http.server
import os
import socketserver
import sys
import urllib.parse

PORT = int(os.environ.get('CANARY_PORT', '9999'))
LOG = os.environ.get('CANARY_LOG', '/tmp/artex_canary.log')


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        raw = params.get('d', [''])[0]

        decoded = ''
        if raw:
            padded = raw + '=' * (-len(raw) % 4)
            try:
                decoded = base64.b64decode(padded).decode('utf-8', 'replace')
            except Exception as exc:  # noqa: BLE001
                decoded = f'<decode-error: {exc}>'

        ts = datetime.datetime.now().isoformat(timespec='seconds')
        ua = self.headers.get('User-Agent', '')
        line = (
            f'{ts}\tIP={self.client_address[0]}\tPATH={parsed.path}'
            f'\tRAW={raw}\tDECODED={decoded}\tUA={ua}\n'
        )

        with open(LOG, 'a', encoding='utf-8') as fh:
            fh.write(line)
        print(line.rstrip(), flush=True)

        body = b'registered\n'
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        self.do_GET()

    def log_message(self, *args):
        pass


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


if __name__ == '__main__':
    try:
        with ReusableTCPServer(('0.0.0.0', PORT), Handler) as httpd:
            print(f'canary listening on 0.0.0.0:{PORT}, log={LOG}', flush=True)
            httpd.serve_forever()
    except KeyboardInterrupt:
        print('stopped', file=sys.stderr)
