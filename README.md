# Iveco 380 EuroClass 12 m per openOMSI

Pullman da linea italiano degli anni '90, costruito da zero per [openOMSI](https://github.com/openOMSI-org/openOMSI), che usa i dati di OMSI 2.
Modello, texture, script e suoni sono **generati da programmi Python**: nessun file è preso da altri bus.

![EuroClass con la livrea Cotral](immagini/cotral.jpg)

*An Iveco 380 EuroClass 12 m intercity coach for openOMSI (OMSI 2 content), generated entirely from Python code. Ready-to-use bus in [Releases](../../releases); the documentation is in Italian.*

## Cosa c'è

- **Due versioni**: cambio sequenziale ZF a 8 marce (AVS) e automatico ZF a 5 marce, entrambe da 345 CV.
- **8 livree**: ARST Sardegna, FMS (Ferrovie Meridionali Sarde), Cotral Lazio, SITA, Trentino Trasporti, ATL Livorno, ARPA Abruzzo e azzurro extraurbano.
- **71 comandi azionabili con il mouse**: plancia, leve, chiave, computer di bordo, finestrino, botole, obliteratrice, cinque bagagliai, aperture di emergenza.
- **Interni da pullman**: pianale alto, 47 posti, cappelliere aperte con luci di lettura, gradini alle due porte, pedana dell'autista.
- **Targhe italiane**, numeri aziendali come quelli veri, display di linea.
- **Luci complete anche di notte**: fanali, luci d'ingombro sul tetto, targa, cruscotto, salone e gradini.
- **Suoni sintetici**: il rumore in cabina è misurato su sette registrazioni fatte a bordo di EuroClass veri.
- **Pioggia sui vetri** con tergicristalli, lavavetri, un po' di sporco.
- **Fisica dalla scheda tecnica e provata nel gioco**: frenata a fondo di circa 5 m/s² in piano, limitatore a 100 km/h, diametro di volta di 17,9 m (scheda Iveco 17,77 m), ruote che sterzano dal lato giusto.

| | |
|---|---|
| ![Posto guida](immagini/guida.jpg) | ![Salone](immagini/salone.jpg) |
| ![Gradini](immagini/gradini.jpg) | ![Coda](immagini/coda.jpg) |

![Le livree](immagini/livree.jpg)

![Livrea delle Ferrovie Meridionali Sarde, di giorno e di notte](immagini/fms.jpg)

## Installazione

Servono OMSI 2 (originale, per esempio da Steam) e openOMSI.

1. Scarica `Iveco_EuroClass.zip` dalla pagina [Releases](../../releases).
2. Estrailo nella cartella di openOMSI: contiene `Vehicles/Iveco_EuroClass` e `Fonts`.
3. Avvia openOMSI e scegli **EuroClass 12 m** nell'elenco dei bus.

Per partire subito: `Maiusc+U` avvia tutto, `.` toglie il freno di stazionamento, `Maiusc+1` e `Maiusc+2` aprono e chiudono le porte.
Tutti gli altri comandi sono in [Leggimi.txt](sorgenti/Leggimi.txt).

Va d'accordo con il [MyWay](https://github.com/pingumen96/iveco-myway-openomsi): i due bus possono stare installati insieme.

## Limiti

- Provato **solo in openOMSI 0.3.62**, non in OMSI 2 originale.
- Niente vendita di biglietti a bordo.
- Le livree SITA e ARPA sono approssimate: delle versioni d'epoca ho trovato poche foto dell'esterno.
- I Trentino Trasporti che ho visto in foto hanno il frontale ristilizzato: qui la livrea è adattata al frontale originale.
- Tinte delle livree e misure dei pezzi interni sono stime.
- I marchi delle aziende sono ridisegnati a mano: simili, non identici. Quello FMS è ricalcato dal logo su Wikimedia Commons.

## Generare il bus dai sorgenti

Servono Windows, Git Bash e Python 3 con `numpy`, `scipy` e `pillow`. I caratteri usati sono quelli di Windows.

```bash
cd sorgenti
cp percorsi.esempio.sh percorsi.sh   # poi scrivi dentro le tue cartelle
./build.sh                           # crea il bus in ../out
./deploy.sh                          # lo copia in openOMSI
```

| File | Cosa genera |
|---|---|
| `model.py`, `interno_a.py`, `interno_b.py`, `geo.py` | carrozzeria, interni, meccanica |
| `assetto.py` | altezze della carrozzeria riportate a quelle della scheda tecnica |
| `liv.py`, `loghi.py`, `loghi.json` | livree e marchi |
| `tex.py`, `tex_i.py`, `icone.py`, `com.py` | texture, quadro, caratteri dei display |
| `scr.py`, `comandi.py` | script: motore, cambio, porte, spie, comandi |
| `snd.py`, `suoni.py`, `suoni_misure.json`, `eventi.json` | suoni e relativi volumi |
| `cfg.py` | file di configurazione, telecamere, specchi |
| `strumenti/` | prove automatiche: foto dal gioco (`shot.sh`, `run.sh`), clic su ogni comando (`clic.py`), frenata e sterzata (`misura.py`), viste rapide del modello senza il gioco (`vista.py`) |

`suoni_misure.json` ed `eventi.json` contengono solo numeri (livelli, frequenze, durate). Foto, video, dépliant e registrazioni consultati **non** sono nel repository, e nemmeno la cartella `rif/` citata nei commenti (i punti misurati sulle foto).

## Da dove vengono le misure

- [Scheda tecnica Iveco 380.12.35 EuroClass (1996) e dépliant (1992)](https://www.tplitalia.it/produttori/Fiat-Iveco.php): 12,00 × 2,50 × 3,265 m, passo 6,21 m, pavimento a 1,118 m, tara 11,5 t, motore 8460.41S da 345 CV e 1600 Nm, cambi ZF.
- Carrozzeria: disegni della scheda tecnica e foto di bus veri su Wikimedia Commons e su siti di appassionati.
- Livrea FMS: foto del 755 e dell'ex 769 su [Photo Transport Italia](https://phototransportitalia.altervista.org/seleziona-regione/sardegna/arst-cagliari/autobus-ed-autosnodati-extraurbani/8750-8769-iveco-euroclass-380-10-29/) e [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Autobus_FMS.jpg).
- Plancia: libretto Iveco per il personale di guida e una foto della plancia del Cotral 5729.
- Suoni: le registrazioni consultate sono elencate in [Leggimi.txt](sorgenti/Leggimi.txt).

## Marchi e diritti

Progetto amatoriale e gratuito, **non collegato né approvato** da Iveco, Irisbus, dalle aziende di trasporto citate, dagli autori di OMSI 2 o di openOMSI. Nomi e marchi appartengono ai rispettivi proprietari e servono solo a riprodurre l'aspetto dei mezzi. Le combinazioni delle targhe sono inventate.

Per ora il repository non ha una licenza: il codice è consultabile, ma i diritti restano all'autore.

Codice scritto con [Claude Code](https://claude.com/claude-code).
