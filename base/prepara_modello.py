# Jai I - ShiduLab
from pathlib import Path
import hashlib, os, shutil, urllib.request, sys
root=Path(__file__).resolve().parent
sha='2ca636d9e81d3d23ca9b60c234fe185d30ec082eeba69ce770fdb0c76559a4f5'
size=5627044224
dst=root/'Shared'/'models'/'ollama_data'/'blobs'/('sha256-'+sha)
url='https://huggingface.co/HauhauCS/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive/resolve/main/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive-Q4_K_M.gguf'
def prepare():
    if dst.exists() and dst.stat().st_size==size: return
    if dst.exists(): raise SystemExit('Modello esistente non valido; spostarlo prima di riprovare.')
    dst.parent.mkdir(parents=True,exist_ok=True)
    part=dst.with_suffix('.part')
    if part.exists(): print('Riavvio download incompleto.')
    if shutil.disk_usage(dst.parent).free+(part.stat().st_size if part.exists() else 0)<size+10*1024*1024: raise SystemExit('Spazio insufficiente: usare una USB exFAT da almeno 8 GB.')
    print('Primo allestimento: scarico 5,63 GB. Poi Jai I funziona offline.',flush=True)
    h=hashlib.sha256(); n=0; last=0
    with urllib.request.urlopen(url,timeout=120) as r,part.open('wb') as f:
        for chunk in iter(lambda:r.read(4*1024*1024),b''):
            f.write(chunk);h.update(chunk);n+=len(chunk)
            if n-last>=100*1024*1024:
                print(f'{n/size:.0%}',flush=True);last=n
    if n!=size or h.hexdigest()!=sha: raise SystemExit('Controllo SHA256 fallito: il modello non verra avviato.')
    os.replace(part,dst)
    print('Modello verificato.',flush=True)
if __name__=='__main__': prepare()
