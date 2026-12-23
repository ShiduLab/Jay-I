"""Jay I — Duplica un allestimento locale senza connessioni di rete."""
import argparse
import hashlib
import shutil
from pathlib import Path

MODEL_SHA = "2ca636d9e81d3d23ca9b60c234fe185d30ec082eeba69ce770fdb0c76559a4f5"
MODEL_BYTES = 5627044224
EXCLUDE = {"chat_data", "logs", "__pycache__", ".git", "USB-VERIFICATA.txt"}

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def ignore(directory, names):
    return [name for name in names if name in EXCLUDE or name.lower().endswith(".log")]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Cartella Jay I completa e già funzionante")
    parser.add_argument("destination", type=Path, help="Nuova cartella, anche su USB")
    args = parser.parse_args()
    src, dst = args.source.resolve(), args.destination.resolve()
    if not src.is_dir() or not (src / "AVVIA.bat").is_file() or not (src / "Shared").is_dir():
        parser.error("L'origine non contiene un allestimento Jay I completo.")
    if dst.exists() or src in dst.parents or dst in src.parents:
        parser.error("Scegli una nuova cartella esterna all'origine.")
    blobs = src / "Shared" / "models" / "ollama_data" / "blobs"
    model = blobs / ("sha256-" + MODEL_SHA)
    if not model.is_file() or model.stat().st_size != MODEL_BYTES or digest(model) != MODEL_SHA:
        parser.error("Modello mancante o non corrispondente al collaudo.")
    entries = [p for p in src.rglob("*") if p.is_file() and not any(part in EXCLUDE for part in p.relative_to(src).parts) and not p.name.lower().endswith(".log")]
    size = sum(p.stat().st_size for p in entries)
    if not dst.parent.is_dir() or shutil.disk_usage(dst.parent).free < size:
        parser.error("Cartella superiore assente o spazio insufficiente.")
    shutil.copytree(src, dst, ignore=ignore)
    copied = dst / model.relative_to(src)
    if copied.stat().st_size != MODEL_BYTES or digest(copied) != MODEL_SHA:
        raise SystemExit("Verifica fallita: non utilizzare la copia.")
    print("Jay I: copia verificata. Avvia AVVIA.bat.")

if __name__ == "__main__":
    main()
