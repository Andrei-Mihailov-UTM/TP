"""A1 si verificarea rezultatelor obtinute din probele profesorului."""
import hashlib
import json
from pathlib import Path
from PIL import Image
from arsenal.forensics.decode import desfa_straturi, sparge_xor
from arsenal.forensics.stego import dezvaluie

baza = Path(__file__).resolve().parent
text = 'Salut'
octeti = text.encode()
print('A1:', repr(octeti), 'primul octet:', octeti[0])
print('Hex:', octeti.hex(), 'refacut:', bytes.fromhex(octeti.hex()))
clar, pasi, motiv = desfa_straturi((baza / 'probe/mesaj.txt').read_bytes())
print('Straturi:', ' -> '.join(pas['strat'] for pas in pasi))
print('Mesaj:', clar.decode())
variante = sparge_xor((baza / 'probe/xor.bin').read_bytes())
print('Candidati XOR imprimabili:', len(variante))
print('Primul candidat:', variante[0])
challenge, pasi, motiv = desfa_straturi((baza / 'probe/challenge.bin').read_bytes())
indicatie = (baza / 'probe/challenge_hint.txt').read_text(encoding='utf-8')
tinta = indicatie.split('=')[-1].strip()
confirmati = [v for v in sparge_xor(challenge) if hashlib.md5(v['rezultat'].encode()).hexdigest() == tinta]
assert len(confirmati) == 1
print('Challenge verificat prin MD5:', confirmati[0])
print('MD5:', tinta)
with Image.open(baza / 'probe/foto.jpg') as original, Image.open(baza / 'stego.png') as stego:
    diferente = [abs(a-b) for a,b in zip(original.convert('RGB').tobytes(), stego.convert('RGB').tobytes())]
print('Diferenta maxima pe canal:', max(diferente))
print('Canale modificate:', sum(diferenta != 0 for diferenta in diferente))
print('Mesaj LSB:', dezvaluie(baza / 'stego.png'))
(baza / 'rezultate/challenge.json').write_text(json.dumps({'straturi': [p['strat'] for p in pasi], 'candidati_confirmati': confirmati, 'md5': tinta}, indent=2) + '\n', encoding='utf-8')
