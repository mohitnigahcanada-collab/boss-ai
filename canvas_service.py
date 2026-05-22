import argparse
import http.server
import sqlite3
import urllib.parse

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        url_parts = urllib.parse.urlparse(self.path)
        path_parts = url_parts.path.strip('/').split('/')
        if len(path_parts) != 2 or path_parts[0] != 'artifact':
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not found')
            return

        artifact_id = path_parts[1]
        conn = sqlite3.connect('state.db')
        cursor = conn.cursor()
        cursor.execute('SELECT data FROM artifacts WHERE id = ?', (artifact_id,))
        row = cursor.fetchone()
        conn.close()

        if row is None:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not found')
            return

        self.send_response(200)
        self.send_header('Content-Security-Policy', 'default-src \'self\'; script-src \'self\' \'unsafe-inline\'; object-src \'none\'')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.end_headers()
        self.wfile.write(row[0])

def run_server():
    server_address = ('', 8002)
    httpd = http.server.HTTPServer(server_address, RequestHandler)
    print('Server is running on port 8002')
    httpd.serve_forever()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()
    if args.serve:
        run_server()
    else:
        print('Ready. Use --serve to start the server.')
        exit(0)