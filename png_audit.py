"""找没人用的图，边缘发虚的图，夹带信息的图。"""
import glob, os, re, struct, sys
from PIL import Image

root = sys.argv[1]
pics = os.path.join(root, sys.argv[2] if len(sys.argv) > 2 else 'assets')
code = os.path.join(root, sys.argv[3] if len(sys.argv) > 3 else 'src')
files = [f for f in glob.glob(os.path.join(code, '**', '*'), recursive=True) + glob.glob(os.path.join(root, '*'))
         if f.endswith(('.js', '.ts', '.html', '.css', '.json')) and not f.endswith('package-lock.json')]
text = '\n'.join(open(f, encoding='utf-8', errors='ignore').read() for f in files)
words = set(re.findall(r'[A-Za-z0-9_]+', text))
# `fox_${pose}_rim` 这种拼出来的名字，开头或结尾对得上就单独列
heads = tuple({a for a in re.findall(r'([A-Za-z0-9_]{3,})\$\{', text)})
tails = tuple({b for b in re.findall(r'\}([A-Za-z0-9_]{3,})`', text)})


def chunks(path):
    d, p = open(path, 'rb').read(), 8
    while p < len(d):
        n = struct.unpack('>I', d[p:p + 4])[0]
        yield d[p + 4:p + 8].decode('latin1')
        p += 12 + n


def used(name):
    """整个名字或去掉开头一段的名字在代码里出现过。"""
    return name in words or ('_' in name and name.split('_', 1)[1] in words)


idle, maybe, soft, extra = [], [], [], []
for f in sorted(glob.glob(os.path.join(pics, '**', '*.png'), recursive=True)):
    name = os.path.splitext(os.path.basename(f))[0]
    if not used(name):
        (maybe if name.startswith(heads) or name.endswith(tails) else idle).append(name)
    if any(0 < a < 255 for a in Image.open(f).convert('RGBA').getchannel('A').tobytes()):
        soft.append(name)
    if [c for c in chunks(f) if c in ('tEXt', 'iTXt', 'zTXt', 'eXIf')]:
        extra.append(name)
print('像是没人用的', len(idle), idle)
print('名字可能是拼出来的，自己再搜一遍', len(maybe), maybe)
print('有半透明的', len(soft), soft)
print('夹带信息的', len(extra), extra)
