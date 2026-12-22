"""python outils/transcrire.py cours.m4a sortie.txt   -> transcription française horodatée. Demande : pip install faster-whisper"""
import sys
from faster_whisper import WhisperModel
if len(sys.argv) != 3: raise SystemExit(__doc__)
P = "Cours d'anatomie, Dr Anca. Tête et cou : os, muscles, artère carotide, artère maxillaire, veine jugulaire interne, nerf trijumeau, nerf facial, nerf vague, pharynx, larynx, thyroïde, langue, parotide, régions, plans, limites, rapports, aponévrose, foramen, processus."
segs, _ = WhisperModel('small', device='cpu', compute_type='int8').transcribe(sys.argv[1], language='fr', beam_size=3, vad_filter=True, initial_prompt=P, condition_on_previous_text=False)
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    for s in segs:
        f.write('[%02d:%02d] %s\n' % (s.start // 60, s.start % 60, s.text.strip())); f.flush()
