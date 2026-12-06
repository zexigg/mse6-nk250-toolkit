"""用法: python build_xdf.py 中文研究版.xdf NK250_调校中文版.xdf
由“MSE6_F01R00DKA1_X10404AD48_中文研究版.xdf”生成 NK250 调校中文版 XDF（仓库内已附生成结果）。
"""
import copy, xml.etree.ElementTree as ET
from pathlib import Path
import argparse
ap = argparse.ArgumentParser(description='生成 NK250 调校中文版 XDF')
ap.add_argument('src', type=Path, help='输入：中文研究版 XDF')
ap.add_argument('out', type=Path, help='输出 XDF 路径')
a = ap.parse_args(); SRC, OUT = a.src, a.out
tree = ET.parse(SRC); r = tree.getroot(); h = r.find('XDFHEADER')
h.find('fileversion').text = '2026.11.24-nk250-tune-1'
h.find('deftitle').text = 'NK250 调校中文版（含放炮/扭矩相关参数）'
h.find('description').text = ('基于“中文研究版”XDF。改动：点火表与喷油修正表转速轴改为 ×64（代码已核实）；'
    '新增收油断油门限、限转确认次数、喷油量下限、闭油门点火下限/目标等7项参数；新增分类“★本次调校相关”。'
    '注意：TunerPro 不会修复本ECU校验，保存后必须运行 学习练习\\检查并修校验.py。')
cats = h.findall('CATEGORY'); NEWCAT = len(cats)
nc = ET.Element('CATEGORY', index=hex(NEWCAT).upper().replace('0X', '0x'), name='★本次调校相关')
h.insert(list(h).index(cats[-1]) + 1, nc)
RPM64 = {'0x1444D9', '0x144ECF', '0x1435E6', '0x143818', '0x1431B1'}
NOTE = {
 '1444F5': '松油门（闭油门）时用的点火曲线：每行12列相同，只随转速变化。当前程序为原厂值；之前的放炮版改的就是最后两行。',
 '144357': '主点火表（模式A）。大油门高负荷第9–11列影响扭矩；最后一行（约9984rpm）影响限转放炮；CRACKLE版改了9024/9984行的第0–3列（空载小油门哒哒哒）。',
 '1445B5': '主点火表（模式B），与表1共用坐标轴，改法与表1相同。',
 '143616': '喷油修正倍率：数值1.00=不修正。C版曾在8000rpm以上最小喷油量列改为1.30/1.15，当前程序为原厂。',
 '143848': '第二张喷油修正倍率，原厂全部1.00。'}
for t in r.findall('XDFTABLE'):
    title = t.findtext('title') or ''
    for a in t.findall('XDFAXIS'):
        e = a.find('EMBEDDEDDATA'); m = a.find('MATH')
        if a.get('id') != 'z' and e is not None and e.get('mmedaddress') in RPM64:
            m.set('equation', 'X*64'); a.find('units').text = 'RPM（×64，已核实）'
    for key, txt in NOTE.items():
        if key in title:
            t.find('description').text = txt + ' ｜ 原说明：' + (t.findtext('description') or '')
            ET.SubElement(t, 'CATEGORYMEM', index=str(len(t.findall('CATEGORYMEM'))), category=str(NEWCAT + 1))
            t.insert(2, t[-1]) if False else None
for t in r.findall('XDFTABLE') + r.findall('XDFCONSTANT'):          # CATEGORYMEM 统一放在 description 之后
    mems = t.findall('CATEGORYMEM')
    for m in mems: t.remove(m)
    pos = list(t).index(t.find('description')) + 1
    for i, m in enumerate(mems): m.set('index', str(i)); t.insert(pos + i, m)
tpl = next(c for c in r.findall('XDFCONSTANT') if '14340A' in c.findtext('title'))
tpl.find('description').text = '限转转速：原码/4 = rpm，原厂 42000 = 10500rpm。转速严格大于此值并连续确认（见限转确认次数）后断油，一回落立即恢复。本次未改。 ｜ ' + tpl.findtext('description')
ET.SubElement(tpl, 'CATEGORYMEM', index='9', category=str(NEWCAT + 1))
NEW = [
 ('0x14341F', 8, False, 'X', '码值', '收油断油门限 [14341F]',
  '原厂38；255=收油不断油（当前程序为255）。B4184 收油请求的进入条件之一，全程序只有两处读取。开关量，中间值只会让断油随进气温度变化，不会“断一半”。'),
 ('0x14342E', 16, False, 'X', '次', '限转确认次数 [14342E]',
  '原厂2：转速连续第3次检测超过限转值才断油。数值越大，空轰时冲过限转越多。'),
 ('0x143A7A', 16, False, 'X', '内部单位', '喷油量下限·稳态 [143A7A]',
  '原厂78。喷油修正倍率乘完之后再卡这个下限（离线模拟已证实）。全工况生效，抬高会让怠速和小油门变浓。'),
 ('0x143A7C', 16, False, 'X', '内部单位', '喷油量下限·快速收油瞬间 [143A7C]',
  '原厂78。某输入信号相对其滤波值快速下降（< -8）时改用此下限，很像收油瞬间。只影响收油后一小段时间。'),
 ('0x1441E2', 8, True, 'X*0.75', 'deg', '闭油门点火下限 [1441E2]',
  '原厂原码-12 = -9°。闭油门点火曲线再往晚推也会被限在这里。'),
 ('0x1441E5', 8, True, 'X*0.75', 'deg', '收油请求时点火目标 [1441E5]',
  '原厂原码-4 = -3°。原厂收油断油期间用这个固定点火角，不查任何点火表。'),
]
uid = 0x7100
for addr, bits, signed, eq, unit, title, desc in NEW:
    c = copy.deepcopy(tpl); c.set('uniqueid', hex(uid)); uid += 1
    c.find('title').text = title; c.find('description').text = desc
    for m in c.findall('CATEGORYMEM'): c.remove(m)
    pos = list(c).index(c.find('description')) + 1
    c.insert(pos, ET.Element('CATEGORYMEM', index='0', category=str(NEWCAT + 1)))
    e = c.find('EMBEDDEDDATA'); e.attrib.clear()
    if signed: e.set('mmedtypeflags', '0x01')
    e.set('mmedaddress', addr); e.set('mmedelementsizebits', str(bits)); e.set('mmedmajorstridebits', '0'); e.set('mmedminorstridebits', '0')
    c.find('units').text = unit; c.find('MATH').set('equation', eq)
    r.append(c)
ET.indent(tree, '  ')
tree.write(OUT, encoding='utf-8', xml_declaration=True)
print('written', OUT, OUT.stat().st_size)
