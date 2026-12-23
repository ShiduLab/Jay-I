from pathlib import Path
import os, sys, subprocess, socket, time, urllib.request, json, shutil, hashlib, webbrowser
root=Path(__file__).resolve().parent
shared=root/'Shared'
runtime=shared/'runtime'
runtime.mkdir(exist_ok=True)
temp=runtime/'temp'
temp.mkdir(exist_ok=True)
engine_path=shutil.which('ollama') or shutil.which('ollama.exe')
if not engine_path: raise SystemExit('Installare Ollama sul PC ospitante e riaprire AVVIA.bat.')
engine=Path(engine_path)
modeldir=shared/'models'/'ollama_data'
model='qwen-9b-uncensored-local:latest'
sha='2ca636d9e81d3d23ca9b60c234fe185d30ec082eeba69ce770fdb0c76559a4f5'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(8*1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def get_port(preferred):
    with socket.socket() as sock:
        try: sock.bind(('127.0.0.1',preferred))
        except OSError: sock.bind(('127.0.0.1',0))
        return sock.getsockname()[1]
def read(url,data=None,timeout=3):
    request=urllib.request.Request(url,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=timeout) as response: return response.read()
def await_url(url,proc):
    for _ in range(120):
        if proc.poll() is not None: raise RuntimeError(f'Processo terminato: {proc.returncode}')
        try: return read(url)
        except Exception: time.sleep(1)
    raise RuntimeError('Tempo di avvio esaurito: '+url)
def stop(proc):
    if proc is not None and proc.poll() is None:
        subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try: proc.wait(timeout=15)
        except subprocess.TimeoutExpired: proc.kill()
from prepara_modello import prepare
prepare()
(shared/'logs').mkdir(exist_ok=True)
if '--cache' in sys.argv:
    cache=Path(os.environ['LOCALAPPDATA'])/'ShiduLab'/'Jay-I'/'models'/sha
    cache.mkdir(parents=True,exist_ok=True)
    for f in modeldir.rglob('*'):
        if not f.is_file(): continue
        target=cache/f.relative_to(modeldir)
        if target.is_file() and target.stat().st_size==f.stat().st_size:
            if f.name=='sha256-'+sha and digest(target)!=sha: pass
            else: continue
        target.parent.mkdir(parents=True,exist_ok=True)
        if shutil.disk_usage(target.parent).free<f.stat().st_size: raise SystemExit('Spazio insufficiente per la cache.')
        print('Copia cache:',f.name,flush=True)
        tmp=target.with_name(target.name+'.part')
        shutil.copy2(f,tmp)
        if f.name=='sha256-'+sha and digest(tmp)!=sha: raise SystemExit('Cache: hash non valido.')
        os.replace(tmp,target)
    modeldir=cache
port=get_port(11435)
chat=get_port(3333)
env=os.environ.copy()
env.update(OLLAMA_MODELS=str(modeldir),OLLAMA_HOST=f'127.0.0.1:{port}',OLLAMA_NO_CLOUD='1',OLLAMA_CONTEXT_LENGTH='4096',OLLAMA_KEEP_ALIVE='5m',OLLAMA_NOPRUNE='1',OLLAMA_NUM_PARALLEL='1',OLLAMA_MAX_LOADED_MODELS='1',CUDA_VISIBLE_DEVICES='-1',OLLAMA_VULKAN='0',HOME=str(runtime),USERPROFILE=str(runtime),TEMP=str(temp),TMP=str(temp),JAY_CHAT_PORT=str(chat),PYTHONUTF8='1')
ep=cp=None
try:
    with (shared/'logs'/'engine.log').open('w',encoding='utf-8') as log:
        ep=subprocess.Popen([str(engine),'serve'],cwd=str(engine.parent),env=env,stdout=log,stderr=subprocess.STDOUT)
        u=f'http://127.0.0.1:{port}'
        tags=json.loads(await_url(u+'/api/tags',ep))
        assert any(m.get('name')==model for m in tags['models']),tags
        print('Motore e modello: OK',flush=True)
        cp=subprocess.Popen([sys.executable,str(shared/'chat_server.py'),'--no-browser'],cwd=str(shared),env=env)
        web=f'http://127.0.0.1:{chat}'
        page=await_url(web,cp)
        assert b'Jay I' in page
        if '--smoke' in sys.argv:
            assert json.loads(read(web+'/ollama/api/tags'))['models']
            print('UI e modello: OK',flush=True)
        elif '--test' in sys.argv:
            assert json.loads(read(web+'/ollama/api/tags'))['models']
            print('UI e proxy: OK',flush=True)
            result=json.loads(read(web+'/ollama/api/generate',{'model':model,'prompt':'Rispondi solo: OK','stream':False,'options':{'num_predict':4,'num_ctx':1024,'num_gpu':0,'num_thread':4}},timeout=180))
            assert result.get('response') or result.get('thinking'),str(result)
            print('Inferenza: OK',result.get('response',''),flush=True)
        else:
            print('Jay I: '+web+' | CTRL+C per arrestare',flush=True)
            webbrowser.open(web)
            cp.wait()
except KeyboardInterrupt:
    print('Arresto Jay I')
finally:
    stop(cp);stop(ep)
