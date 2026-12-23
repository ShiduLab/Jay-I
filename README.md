# Jay I

![Jay I, chiavetta ShiduLab](Jay-I-cover-viola.webp)
## AI sbrigliata su USB
**ShiduLab · SofficiWare · FrugoTutto** — 23 dicembre 2026

Jay I (Gei Ai) è la variante Windows x64 allestita nei Laboratori Shidu da una chiavetta exFAT da 8 GB. Motore Ollama CPU, Python portatile, chat web e modello Qwen 3.5 9B Q4_K_M. Non è un sistema operativo avviabile e non è un nuovo modello addestrato da ShiduLab.

Dossier: [PDF](Jay-I-Report.pdf) · [DOCX](Jay-I-Report.docx) · [SofficiWare](https://www.shidulab.org/SofficiWare-ShiduLab/Jay-I.html).

### Misure osservate
- Base senza pesi: 112,7 MB.
- Modello: 5.627.044.224 byte, SHA-256 verificata prima e dopo il trasferimento.
- Pacchetto: circa 5,74 GB; chiavetta con 2,29 GB liberi.
- Windows 10 x64, i5-8265U, 16 GB RAM. 4 thread CPU, contesto 4096, GPU 0.
- Primo dialogo in italiano: 123 token / 2 min 18 s, incluso il caricamento iniziale.

### Preparazione

Il preparatore duplica una cartella Jay I completa e già funzionante su un disco o su una chiavetta exFAT/NTFS, senza connessioni Internet. Richiede Python 3.10+ per la sola duplicazione. Chiudere Jay I prima di procedere.

```powershell
python prepara-jay-i.py D:\JayI E:\JayI
```

Sostituire i percorsi con quelli effettivi. La cartella di destinazione non deve esistere. Il preparatore verifica i pesi prima e dopo la copia ed esclude cronologia e log. Avviare AVVIA.bat e accedere a http://localhost:3333. La porta 11435 è dedicata al motore locale. Attendere il caricamento del modello, terminare l'applicazione prima di espellere la USB. La chat è accessibile anche in LAN, senza autenticazione: solo reti fidate; non pubblicare la porta 3333.

Il preparatore non scarica componenti e non crea una prima installazione da zero. L'inferenza non richiede Internet. Le risposte vanno verificate.


## Jay I Standalone - SL 1.0
[Sorgente originale ShiduLab e licenza](standalone/README.md) - uso non commerciale gratuito, accordo separato per monetizzazione. Vedi [SL 1.0](standalone/LICENSE.txt).
