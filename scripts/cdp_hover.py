import base64
import json
import time
import urllib.request

import websocket

objs = json.load(urllib.request.urlopen("http://127.0.0.1:9229/json"))
page = [o for o in objs if o.get("type") == "page" and "index.html" in o.get("url", "")][0]
ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=20)
seq = 0


def send(method, params=None):
    global seq
    seq += 1
    ws.send(json.dumps({"id": seq, "method": method, "params": params or {}}))
    while True:
        r = json.loads(ws.recv())
        if r.get("id") == seq:
            return r


send("Runtime.evaluate", {"expression": "document.querySelector('.ratio-block').scrollIntoView({block:'start'})"})
time.sleep(1)
expr = "(()=>{const c=Chart.getChart('ratioChart_chinext_dividend'); const r=c.canvas.getBoundingClientRect(); const x=r.left+r.width*0.55, y=r.top+r.height*0.45; c.canvas.dispatchEvent(new MouseEvent('mousemove',{clientX:x,clientY:y,bubbles:true})); return JSON.stringify({x,y,state:!!c.options.plugins.ratioCrosshair.state.hover});})()"
send("Runtime.evaluate", {"expression": expr, "returnByValue": True})
time.sleep(1)
shot = send("Page.captureScreenshot", {"format": "png"})
open("china-index-compass/crosshair.png", "wb").write(base64.b64decode(shot["result"]["data"]))
print("shot")
