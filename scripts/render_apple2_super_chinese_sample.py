"""Render the fixed A-disc specimen only, from the verified local disk image."""
import argparse
import hashlib
from pathlib import Path
from PIL import Image
TEXT = '视野无限广，窗外有蓝天。'
SOURCE = '2a6f6d3fd80ea1914962d2e598bb17f982fc39ceecf2ea3a705b749315042e5a'
def render(path):
    src = path.read_bytes()
    if len(src) != 163840 or hashlib.sha256(src).hexdigest() != SOURCE:
        raise ValueError('Unexpected A-disc image; SHA-256 must match the verified source.')
    wanted = {tuple(b-160 for b in c.encode('gb2312')):i
              for i,c in enumerate(TEXT) if c not in '，。'}
    image = Image.new('RGBA', (len(TEXT)*15, 14), (0,0,0,0))
    seen = set()
    for o in range(0, len(src), 32):
        k=tuple(src[o:o+2])
        if k not in wanted: continue
        assert k not in seen
        seen.add(k)
        for x,(hi,lo) in enumerate(zip(src[o+2:o+17],src[o+17:o+32])):
            assert not ((hi&128) or (lo&1))
            bits=(hi<<7)|(lo>>1)
            for y in range(14):
                if bits & (1<<(13-y)):
                    image.putpixel((wanted[k]*15+x,y),(28,31,33,255))
    assert seen == set(wanted)
    return image
if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('local_a_disc',type=Path)
    p.add_argument('output_png',type=Path)
    a=p.parse_args()
    render(a.local_a_disc).save(a.output_png)
