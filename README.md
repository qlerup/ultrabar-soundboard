# Soundboard for UltraBar X

Design in progress. This repository currently contains the compact and five-slot panel layouts. The preview uses example labels and does not play audio.

![Five-slot soundboard design](preview.png)

The planned workflow keeps the MP3 files on the PC. Core displays labels and sends a pad selection. Stop ends the clip while leaving the voice channel active. The intended output is VB-CABLE.

Studio 0.52.96 cannot bind custom scene pads to local audio playback or select MP3 files through its package API. This design is not an installable Store release.

## Render the design

Use Python 3.12 with Pillow and add the UltraBar Studio workspace directory to PYTHONPATH. Run `python preview.py` from this folder. This validates the layout and writes icon.png and preview.png using the Studio renderer. No microphone, audio output, Core or live Studio session is used.
