import json, subprocess, sys, itertools
class MCP:
    def __init__(self, args=("--connect","127.0.0.1:7979")):
        self.p = subprocess.Popen(["/Users/noel/.local/bin/cadcraft-cli","mcp",*args],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.ids = itertools.count(1)
        self.req("initialize", {"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"py","version":"1"}})
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n")
    def req(self, method, params=None):
        i = next(self.ids)
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","id":i,"method":method,"params":params or {}})+"\n"); self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            if not line: raise RuntimeError("closed")
            m = json.loads(line)
            if m.get("id") == i:
                if "error" in m: raise RuntimeError(m["error"])
                return m["result"]
    def call(self, name, **args):
        r = self.req("tools/call", {"name":name,"arguments":args})
        return r
    def text(self, name, **args):
        r = self.call(name, **args)
        return "\n".join(c.get("text","") for c in r.get("content",[]) if c.get("type")=="text")
if __name__ == "__main__":
    m = MCP()
    for t in m.req("tools/list")["tools"]:
        print("==", t["name"], ":", t.get("description","")[:300])
        print("   ", json.dumps(t.get("inputSchema",{}).get("properties",{}))[:400])
