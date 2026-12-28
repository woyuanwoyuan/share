import sys, zipfile, re
from xml.etree import ElementTree as ET

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'

path = sys.argv[1]
out_path = sys.argv[2]
z = zipfile.ZipFile(path)
slides = sorted(
    [n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)],
    key=lambda n: int(re.search(r'(\d+)', n.split('/')[-1]).group(1)),
)

lines = []


def emit(s=''):
    lines.append(s)


def shape_text(sp):
    out = []
    for para in sp.iter(A + 'p'):
        runs = []
        for node in para.iter():
            if node.tag == A + 't':
                runs.append(node.text or '')
            elif node.tag == A + 'br':
                runs.append('\n')
        txt = ''.join(runs).strip()
        pPr = para.find(A + 'pPr')
        lvl = int(pPr.get('lvl', '0')) if pPr is not None else 0
        if txt:
            out.append((lvl, txt))
    return out


def walk(tree_root):
    for sp in tree_root.iter():
        if sp.tag == A + 'tbl':
            yield ('table', sp)
        elif sp.tag == P + 'sp':
            yield ('shape', sp)


for i, name in enumerate(slides, 1):
    root = ET.fromstring(z.read(name))
    emit('=' * 100)
    emit('### SLIDE %d' % i)
    emit('=' * 100)
    for kind, sp in walk(root):
        if kind == 'table':
            emit('--- [TABLE] ---')
            for tr in sp.findall(A + 'tr'):
                cells = []
                for tc in tr.findall(A + 'tc'):
                    ctext = ' '.join(
                        ''.join(t.text or '' for t in para.iter(A + 't')).strip()
                        for para in tc.iter(A + 'p')
                    ).strip()
                    cells.append(ctext)
                emit(' | '.join(cells))
            emit('--- [/TABLE] ---')
        else:
            for lvl, txt in shape_text(sp):
                emit('  ' * lvl + txt)

with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
