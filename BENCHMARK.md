# Jay I StarSol — Primo benchmark reale

23 dicembre 2026 · ShiduLab · FrugoTutto / BugHunted

## Configurazione

- Avvio: AVVIA.bat direttamente da chiavetta ShiduLab 8 GB, exFAT.
- PC: Windows 10 x64, Intel Core i5-8265U, 16 GB RAM.
- Modello: Qwen 3.5 9B Q4_K_M; Ollama CPU; contesto 4096 token; temperatura 0,7.
- Misurazione: HUD della risposta completata dopo il ripristino della telemetria.

| Misura | Valore |
|---|---:|
| Tempo totale (anche tempo motore) | 9m 38s |
| Caricamento modello | 2m 47s |
| Attesa primo token | 3m 04s |
| Token in ingresso | 157 |
| Token generati dal motore | 1.172 |
| Velocità generativa | 2,97 tok/s |
| RAM a fine risposta | 97% |
| RAM libera a fine risposta | 0,3 GB |
| CPU a fine risposta (lettura istantanea) | 7,9% |

## Esito

Avvio da USB e inferenza completati. HUD verificato dal vivo; il collaudo prestazionale per l'uso quotidiano non è superato su questa macchina. La risposta visibile è molto più breve del conteggio generato: non è stato misurato separatamente l'eventuale ragionamento interno.

Prossime misure: confronto con modelli più leggeri, avvio a modello già caricato, verifica dei token di ragionamento. Non sono ancora disponibili benchmark comparabili su altri PC.

## Telemetria e bug Stop

CPU, RAM, tempo trascorso, token, velocità e tempo al primo token; alla conclusione anche caricamento, token in ingresso e tempo motore. I dati restano associati alla risposta dopo Stop. Contatori durante lo streaming stimati; conteggi finali restituiti da Ollama. Gestione delle disconnessioni volontarie corretta nel server locale (WinError 10053).
Il pacchetto StarSol originale è stato costruito prima di questa modifica. Sorgenti aggiornati separatamente.

Scheda: https://www.shidulab.org/SofficiWare-ShiduLab/Jay-I.html#benchmark-starsol

## Secondo collaudo — modello già caricato (24 dicembre 2026)

Stessa configurazione e temperatura 0,7; prompt diverso e conversazione proseguita. Tempo di caricamento riportato dall'HUD: 0,0 s.

| Misura | Primo collaudo | Secondo collaudo |
|---|---:|---:|
| Tempo totale | 9m 38s | 6m 52s |
| Tempo motore | 9m 38s | 6m 51s |
| Caricamento | 2m 47s | 0,0 s |
| Primo token | 3m 04s | 14,0 s |
| Token in ingresso | 157 | 288 |
| Token generati | 1.172 | 1.105 |
| Velocità generativa | 2,97 tok/s | 2,78 tok/s |
| RAM (lettura a risposta completata) | 97% | 57% |
| RAM libera (lettura a risposta completata) | 0,3 GB | 6,8 GB |
| CPU (lettura istantanea) | 7,9% | 7,2% |

L'assenza del caricamento riduce l'attesa iniziale; la velocità di generazione rimane intorno a 3 tok/s. La RAM mostrata dopo la risposta non è il picco durante l'inferenza, né dimostra che il modello resti residente a quel momento. Prompt differenti: confronto descrittivo, non benchmark controllato. Prestazioni quotidiane ancora insufficienti su questo PC.
