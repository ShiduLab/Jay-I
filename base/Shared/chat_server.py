# Jay I - ShiduLab License SL 1.0
# Original standalone local server. No third-party application code.
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import urllib.request, urllib.error, json, os, sys, threading, base64, io, zipfile, xml.etree.ElementTree as ET, ctypes, time
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'chat_data'
DATA.mkdir(exist_ok=True)
HISTORY=DATA/'history.json'
PORT=int(os.environ.get('JAY_CHAT_PORT','3333'))
UP='http://'+os.environ.get('OLLAMA_HOST','127.0.0.1:11435').removeprefix('http://')
LOCK=threading.Lock()
LIMIT=16*1024*1024
CPU_LOCK=threading.Lock()
CPU_LAST=None
def cpu_percent():
    global CPU_LAST
    idle=ctypes.c_ulonglong();kernel=ctypes.c_ulonglong();user=ctypes.c_ulonglong()
    try:
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle),ctypes.byref(kernel),ctypes.byref(user)):return None
        now=(idle.value,kernel.value+user.value)
        with CPU_LOCK:
            old=CPU_LAST;CPU_LAST=now
        if old is None or now[1]<=old[1]:return None
        return round(max(0,min(100,100*(1-(now[0]-old[0])/(now[1]-old[1])))),1)
    except Exception:return None
def stats():
    class Mem(ctypes.Structure):
        _fields_=[('size',ctypes.c_ulong),('load',ctypes.c_ulong),('total',ctypes.c_ulonglong),('avail',ctypes.c_ulonglong),('totalpage',ctypes.c_ulonglong),('availpage',ctypes.c_ulonglong),('totalv',ctypes.c_ulonglong),('availv',ctypes.c_ulonglong),('avex',ctypes.c_ulonglong)]
    m=Mem();m.size=ctypes.sizeof(Mem)
    try: ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return {'ram':m.load,'free_gib':round(m.avail/2**30,1),'threads':os.cpu_count(),'cpu':cpu_percent()}
    except Exception:return {'threads':os.cpu_count(),'cpu':cpu_percent()}
def docx_text(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        f=z.getinfo('word/document.xml')
        if f.file_size>8*1024*1024: raise ValueError('Documento troppo grande')
        x=ET.fromstring(z.read(f))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    return '\n'.join(''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in x.findall('.//w:p',ns))
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,typ='application/json; charset=utf-8'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
    def err(self,msg,status=400):self.send(status,{'error':str(msg)})
    def valid_host(self):return self.headers.get('Host','') in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def do_GET(self):
        if not self.valid_host():return self.err('Host non valido',403)
        if self.path=='/':return self.send(200,(ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
        if self.path=='/api/history':
            with LOCK:
                try: state=json.loads(HISTORY.read_text(encoding='utf-8'))
                except FileNotFoundError:state={}
            return self.send(200,state)
        if self.path=='/api/stats':return self.send(200,stats())
        if self.path=='/ollama/api/tags':
            try:
                with urllib.request.urlopen(UP+'/api/tags',timeout=5) as r:return self.send(200,r.read())
            except Exception as e:return self.err(e,502)
        return self.err('Non trovato',404)
    def body(self):
        length=int(self.headers.get('Content-Length','0'))
        if length<1 or length>LIMIT:raise ValueError('Richiesta troppo grande o vuota')
        return json.loads(self.rfile.read(length))
    def do_POST(self):
        if not self.valid_host() or self.headers.get('Origin') not in (None,f'http://127.0.0.1:{PORT}',f'http://localhost:{PORT}') or not self.headers.get('Content-Type','').startswith('application/json'):return self.err('Richiesta non autorizzata',403)
        try:
            b=self.body()
            if self.path=='/api/history':
                if not isinstance(b,dict) or not isinstance(b.get('chats',[]),list):raise ValueError('Cronologia non valida')
                with LOCK:
                    tmp=HISTORY.with_suffix('.tmp');tmp.write_text(json.dumps(b,ensure_ascii=False),encoding='utf-8');os.replace(tmp,HISTORY)
                return self.send(200,{'ok':True})
            if self.path=='/api/docx':
                return self.send(200,{'text':docx_text(base64.b64decode(b['data'],validate=True))[:200000]})
            if self.path not in ('/ollama/api/chat','/ollama/api/generate'):return self.err('Non trovato',404)
            if not isinstance(b,dict) or not isinstance(b.get('model'),str) or b['model'].endswith('-cloud'):raise ValueError('Modello locale richiesto')
            if self.path.endswith('/chat'):
                if not isinstance(b.get('messages'),list) or any(m.get('role') not in ('system','user','assistant') or not isinstance(m.get('content'),str) for m in b['messages']):raise ValueError('Messaggi non validi')
            req=urllib.request.Request(UP+self.path.removeprefix('/ollama'),data=json.dumps(b).encode(),headers={'Content-Type':'application/json'})
            try: response=urllib.request.urlopen(req,timeout=240)
            except urllib.error.HTTPError as e:return self.send(e.code,e.read())
            with response:
                if not b.get('stream',True):return self.send(200,response.read())
                self.send_response(200);self.send_header('Content-Type','application/x-ndjson');self.send_header('Cache-Control','no-store');self.end_headers()
                try:
                    for line in response:self.wfile.write(line);self.wfile.flush()
                except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
        except (ValueError,KeyError,TypeError,zipfile.BadZipFile) as e:self.err(e)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
        except Exception as e:
            try:self.err(e,502)
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
    def log_message(self,*args):pass
if __name__=='__main__':
    print(f'Jay I ShiduLab | http://127.0.0.1:{PORT}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',PORT),Handler).serve_forever()
