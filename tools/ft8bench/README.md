# ft8bench - misura del decoder FT8

Programma `ft8bench` (target CMake, `lib/ft8bench.f90`) che chiama direttamente il decoder FT8 di JTDX
su file WAV (12 kHz, 16 bit, 15 s), con gli stessi parametri della GUI.

    ninja ft8bench
    PYTHONPATH=<TornadoFT8> python3 gen.py bench_wav     # 180 slot a 1 segnale (-12..-23 dB) + 40 slot affollati
    python3 score.py bench_wav --bench ./ft8bench --args "-c 1 -s 1"

Opzioni: `-c` cicli (1..3), `-s` sensibilita' (0..2), `-d` profondita', `-f` frequenza RX.

## Risultati (segnali simulati, rumore bianco, 80 slot piu' difficili)

| opzioni            | busy (14 segnali/slot) | -21 dB | -23 dB | falsi | tempo |
|--------------------|-----------------------:|-------:|-------:|------:|------:|
| `-c 1 -s 1` (prima) | 87,5 %                 | 33 %   | 3 %    | 0     | 1x    |
| `-c 3 -s 2` (ora)   | 88,9 %                 | 37 %   | 3 %    | 0     | 2x    |

Con `-c 1 -s 1` sull'intero set: 100 % fino a -17 dB, 97 % a -19 dB, 33 % a -21 dB, busy 88 %.
Il decoder e' gia' vicino al limite teorico del codice LDPC(174,91): il guadagno ottenibile con le
sole opzioni e' piccolo (circa 0,3 dB). Il fork imposta ora `NFT8Cycles=3` e `FT8Sensitivity=2`
come valori predefiniti (le impostazioni gia' salvate non cambiano).
Test su rumore bianco: il QRM e il QSB reali vanno misurati con registrazioni vere.
