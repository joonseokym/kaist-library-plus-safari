"""Adapts the staged extension copy (safari/web-extension) for Safari.

- Drops minimum_chrome_version (Chrome-only key).
- Safari's manifest content_scripts may not honour "world": "MAIN". Those
  scripts are taken out of the manifest and registered from background.js
  with scripting.registerContentScripts, which Safari runs in the page world
  (Safari 16.4+). The scripts themselves are unchanged.
"""
import json
import os
import sys

out = sys.argv[1]
path = os.path.join(out, 'manifest.json')
with open(path, encoding='utf-8') as f:
    m = json.load(f)

m.pop('minimum_chrome_version', None)

main, keep = [], []
for i, cs in enumerate(m['content_scripts']):
    if cs.get('world') == 'MAIN':
        main.append({
            'id': 'klp-main-%d' % i,
            'matches': cs['matches'],
            'js': cs['js'],
            'runAt': cs.get('run_at', 'document_idle'),
            'world': 'MAIN',
            'persistAcrossSessions': True,
        })
    else:
        keep.append(cs)
m['content_scripts'] = keep

if main:
    perms = m.setdefault('permissions', [])
    if 'scripting' not in perms:
        perms.append('scripting')

with open(path, 'w', encoding='utf-8') as f:
    json.dump(m, f, ensure_ascii=False, indent=2)
    f.write('\n')

if main:
    with open(os.path.join(out, 'background.js'), 'a', encoding='utf-8') as f:
        f.write('''
// ---- Safari build (added by safari/adapt.py) ----
// Page-world scripts, registered here instead of in the manifest.
const KLP_MAIN_WORLD = %s;
async function klpRegisterMainWorld() {
  try {
    const ids = KLP_MAIN_WORLD.map((s) => s.id);
    const have = await chrome.scripting.getRegisteredContentScripts({ ids });
    if (have.length) await chrome.scripting.unregisterContentScripts({ ids: have.map((s) => s.id) });
    await chrome.scripting.registerContentScripts(KLP_MAIN_WORLD);
  } catch (e) {
    console.error('KAIST Library Plus: page scripts not registered', e);
  }
}
// Runs each time the background script starts, so the list always
// matches this version of the extension.
klpRegisterMainWorld();
''' % json.dumps(main, indent=2))
