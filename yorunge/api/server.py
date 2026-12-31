"""Yörünge Avcısı bot API'si. Çalıştır: python server.py  (sadece standart kütüphane)"""
import json, math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STEP, FLIGHT, GAP, HIT = 1/120, 30, 0.26, 0.17
LEAD = 60  # ağ gecikmesi payı: en erken 0,5 sn sonrasına plan yap

def diff(a, b):
    return abs(math.atan2(math.sin(a-b), math.cos(a-b)))

def speed(s, level):
    return (1 if level % 2 else -1)*(1.4+min(level, 10)*0.12)*(1+0.6*math.sin(s*0.017))*STEP

def karar(d):
    level, tick, rot = int(d["level"]), int(d["tick"]), float(d["rot"])
    stuck = [float(x) for x in d["stuck"][:20]]
    diamonds = [float(x) for x in d["diamonds"][:10]]
    # rots[i] = tick+i anındaki gezegen açısı
    rots = [rot]
    for i in range(1, LEAD+2400+FLIGHT):
        rots.append(rots[-1]+speed(tick+i, level))
    bos = None
    for w in range(LEAD, LEAD+2400):
        # tick+w adımında ateşlenen roket, FLIGHT-1 adım sonra çarpar
        a = math.pi/2 - rots[w+FLIGHT]
        if not all(diff(a, s) > GAP+0.02 for s in stuck):
            continue
        if not diamonds or any(diff(a, x) < HIT*0.6 for x in diamonds):
            return {"atesTick": tick+w}
        if bos is None:
            bos = tick+w
        if w > LEAD+240:
            break
    return {"atesTick": bos if bos is not None else -1}

class H(BaseHTTPRequestHandler):
    def send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/karar":
            return self.send(404, {"hata": "yok"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 4096:
                raise ValueError
            self.send(200, karar(json.loads(self.rfile.read(n))))
        except Exception:
            self.send(400, {"hata": "geçersiz istek"})

if __name__ == "__main__":
    print("API hazır: http://0.0.0.0:8000")
    ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
