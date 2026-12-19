#!/usr/bin/env python3
"""Assemble docs/index.html à partir de src/ (shell.html + fonts.css + app.css + design.css + app.js),
puis met à jour l'empreinte de version (tools/release.py)."""
import os, subprocess, sys, json, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(R, 'src', p), encoding='utf-8').read() if os.path.exists(os.path.join(R, 'src', p)) else ''
css = rd('app.css') + '\n' + rd('design.css')
js = rd('app.js')
for bad in ('</script', '</style'):
    assert bad not in js.lower() if bad == '</script' else bad not in css.lower(), bad
out = rd('shell.html').replace('/*FONTS*/', rd('fonts.css')).replace('/*CSS*/', css).replace('/*JS*/', js)
open(os.path.join(R, 'docs', 'index.html'), 'w', encoding='utf-8').write(out)
v = json.load(open(os.path.join(R, 'src', 'version.json')))
v['builtAt'] = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'
json.dump(v, open(os.path.join(R, 'docs', 'version.json'), 'w'))
subprocess.run([sys.executable, os.path.join(R, 'tools', 'release.py')], check=True)
