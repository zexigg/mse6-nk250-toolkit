"""用法:  python 检查并修校验.py 我改的.bin --base 原厂备份.bin [--verify CHECKSUM_NATIVE_VERIFY.py]
1) 和基线逐字节对比，列出你改了哪些地址、落在哪张表里（防止改错/越界）
2) 重算两组校验和，另存为 xxx_已校验.bin（不覆盖你的原文件）
3) 如提供 --verify，调用原生校验器复核
适用: F01R00DKA1 / X10404AD48, 文件大小 0x180000 (1572864) 字节
"""
import argparse, hashlib, json, struct, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser(description='MSE6 NK250 BIN 改动检查与校验和修复')
ap.add_argument('bin', type=Path, help='你修改过的 BIN')
ap.add_argument('--base', type=Path, required=True, help='同一 ECU 读出的原厂完整备份（基线）')
ap.add_argument('--verify', type=Path, help='可选：原生校验器脚本，输出 JSON')
args = ap.parse_args()

# 已知对象: 起始地址, 字节数, 名称
KNOWN = [(0x1444F5, 192, '点火相位特性表(闭油门点火) 16行x12列 1字节'),
         (0x144357, 192, '最佳点火相位表1 16x12 1字节'), (0x1445B5, 192, '最佳点火相位表3 16x12 1字节'),
         (0x144417, 192, '最佳点火相位表2 16x12 1字节'),
         (0x143616, 512, '喷油修正倍率1 16x16 2字节'), (0x143848, 512, '喷油修正倍率2 16x16 2字节'),
         (0x14341F, 1, '收油断油门限(38=原厂, 255=不断油)'), (0x14340A, 2, '转速限制值'),
         (0x143A7A, 2, '喷油量下限(稳态)'), (0x143A7C, 2, '喷油量下限(收油瞬间)'),
         (0x1441C3, 0x23, '点火步进/限值(收油/回油) 1441C3~1441E5'), (0x144ECF, 16, '主点火表转速轴 x64'),
         (0x140038, 8, '校验和1'), (0x14014C, 8, '校验和2')]


def where(a):
    for s, n, name in KNOWN:
        if s <= a < s + n:
            return name
    return None


src = args.bin
data = bytearray(src.read_bytes()); base = args.base.read_bytes()
assert len(data) == len(base) == 0x180000, '文件大小不对，应为 1572864 字节'
diff = [i for i in range(len(base)) if base[i] != data[i]]
groups = {}
for i in diff:
    groups.setdefault(where(i) or '!! 未知区域 !!', []).append(i)
print(f'和基线相比改了 {len(diff)} 个字节:')
for name, l in groups.items():
    print(f'  {name}: {len(l)} 字节, 地址 0x{l[0]:X} ~ 0x{l[-1]:X}')
unknown = groups.get('!! 未知区域 !!', [])
if unknown:
    print('\n警告: 有改动落在已知表之外，可能改错了地方或写越界了。先别刷，查清楚:')
    print('  ', ' '.join(f'0x{i:X}' for i in unknown[:40]))
for d in (0x140030, 0x140144) * 2:   # 跑两遍: 两组校验的范围互相包含对方的校验字段
    s, e = struct.unpack_from('>II', data, d)
    cs = sum(w for (w,) in struct.iter_unpack('>H', bytes(data[s:e + 1]))) & 0xFFFFFFFF
    struct.pack_into('>II', data, d + 8, cs, cs ^ 0xFFFFFFFF)
out = src.with_name(src.stem + '_已校验.bin'); out.write_bytes(data)
print(f'\n已另存: {out}\nSHA256: {hashlib.sha256(data).hexdigest()}')
if args.verify:
    r = json.loads(subprocess.run([sys.executable, str(args.verify), str(out)],
                                  capture_output=True, text=True).stdout)
    ok = all(x['matches'] for x in r['full_native_leaf_sums']) and r['header_return'] == 1
    print(f'原生校验器: {"通过" if ok else "未通过，不要刷！"}')
else:
    print('未提供 --verify，跳过原生校验器复核。')
