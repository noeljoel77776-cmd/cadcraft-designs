import json, socket, sys
def send(cmd, params=None, timeout=600):
    s = socket.create_connection(('127.0.0.1', 9876), timeout=timeout)
    s.sendall(json.dumps({'type': cmd, 'params': params or {}}).encode())
    buf = b''
    while True:
        chunk = s.recv(65536)
        if not chunk: break
        buf += chunk
        try: return json.loads(buf)
        except ValueError: continue
    return json.loads(buf)
def run(code): return send('execute_code', {'code': code})
if __name__ == '__main__':
    p = sys.argv[1]
    print(json.dumps(run(f"exec(compile(open({p!r}).read(), {p!r}, 'exec'), {{'__name__': '__main__'}})"))[:3000])
