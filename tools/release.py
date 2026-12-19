#!/usr/bin/env python3
"""Prépare une publication : calcule l'empreinte de tous les fichiers de docs/ et l'écrit dans docs/sw.js.
Si un seul fichier a changé, l'empreinte change : chaque appareil installé télécharge la mise à jour
et l'utilise au lancement suivant. À lancer avant chaque commit qui touche docs/."""
import hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'docs')
h = hashlib.sha256()
for base, _, files in sorted(os.walk(D)):
    for f in sorted(files):
        if f == 'sw.js': continue
        p = os.path.join(base, f); h.update(os.path.relpath(p, D).encode()); h.update(open(p, 'rb').read())
app = json.load(open(os.path.join(D, 'version.json')))['version']
ver = f"{app}+{h.hexdigest()[:10]}"
sw = os.path.join(D, 'sw.js'); s = open(sw, encoding='utf-8').read()
s = re.sub(r"const VERSION = '[^']*';", f"const VERSION = '{ver}';", s)
open(sw, 'w', encoding='utf-8').write(s)
print('version publiée :', ver)
