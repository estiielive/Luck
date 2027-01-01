"""Writes the captions of a film as .srt, with the names of the speakers where they change:  python3 film/captions.py film/one-second OUT.srt   (also prints when every line starts)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); film, out = os.path.abspath(sys.argv[1]), sys.argv[2]; sys.path[:0] = [film, HERE]
from shots import reel
r = reel(os.path.abspath(HERE + '/../../.claude/skills/what-if-3d'))[1]; T = lambda t: (lambda m: f'{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}')(max(0, round(t * 1000)))
L = sorted(r.captions()); L = [(b, min(e, L[i + 1][0]) if i + 1 < len(L) else e, x, k, w) for i, (b, e, x, k, w) in enumerate(L)]
open(out, 'w', encoding='utf-8').write('\n'.join(f'{i + 1}\n{T(b)} --> {T(e)}\n{x}\n' for i, (b, e, x, k, w) in enumerate(L)))
print(len(L), 'captions', *(f'{int(a // 60)}:{a % 60:04.1f} {k}' for k, a in r.start.items()), sep='\n')
