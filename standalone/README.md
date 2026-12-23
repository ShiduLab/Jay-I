# Jay I — SL 1.0

![Jay I, chiavetta ShiduLab](../Jay-I-cover-viola.webp)

Edizione Standalone per Windows x64, con interfaccia e server locale originali ShiduLab.
La licenza del codice è [ShiduLab License SL 1.0](LICENSE.txt): uso personale e condivisione non commerciale gratuiti; per monetizzare il software occorre un accordo commerciale. Le componenti di terzi mantengono le proprie licenze (vedi [avvisi](THIRD-PARTY.txt)).

Funzionalità: chat in streaming, cronologia sul dispositivo, istruzioni persistenti, temperatura, selezione del modello, allegati di testo e DOCX, esportazione delle conversazioni, arresto della generazione. La UI è accessibile solo da localhost. Non sono inclusi OCR, PDF o encoder visivo; il motore fornito con il pacchetto è CPU x64.

Nel pacchetto completo: avviare AVVIA.bat per usare il modello dal dispositivo oppure AVVIA-CON-CACHE-PC.bat per copiare i pesi sul disco ospitante. Attendere l'avvio del motore; usare Ctrl+C per arrestarlo prima di espellere USB.

Il sorgente in questa cartella non comprende binari o modelli. Per usare i sorgenti con una distribuzione runtime autorizzata, mettere i file avvia.py, AVVIA.bat, AVVIA-CON-CACHE-PC.bat nella radice e chat_server.py, index.html in Shared/. I binari e il modello devono essere presenti nelle sottocartelle Shared/bin, Shared/python e Shared/models/ollama_data (vedi avvia.py).

ShiduLab · https://www.shidulab.org/
