"""Merge MDTH Wiki (wikimdth2.netlify.app) data and the Thao Lược table into site/data.json.

Inputs (sources/raw/wiki/, extracted from the wiki's app.js and data_js/ on 23/12/2026):
  skills.json  - 183 tactics with launchChance and VN/EN/ZH descriptions
  innate.json  - 81 innate (tự mang) tactics keyed by Chinese hero name
  rules__binh_thu_langpack.js - names of 88 generic + 24 exclusive Thao Lược (no effects)

Adds / updates in data.json:
  SC[i].rate  launch chance text ('27.5%→50%'), SC[i].r numeric max (0..1), SC[i].rEst=1 if estimated
  SC          new tactics present on the wiki but missing here (src 'wiki')
  HC[i].ownRate, HC[i].ownR; fills ownDesc/own when empty
  TL          Thao Lược table (see TL_* below). m = modifiers used by the simulator.

Idempotent. Usage: python3 scripts/wiki_merge.py
"""
import json, os, re, unicodedata
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f'{ROOT}/site/data.json'
W = f'{ROOT}/sources/raw/wiki'
D = json.load(open(P, encoding='utf-8'))
S = json.load(open(f'{W}/skills.json', encoding='utf-8'))
I = json.load(open(f'{W}/innate.json', encoding='utf-8'))


def fold(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('đ', 'd').replace('Đ', 'D')
    return re.sub(r'\s+', ' ', s.lower()).strip()


def rmax(txt):
    """'27.5%→50%' -> 0.5 ; '100%' -> 1.0 ; None -> None"""
    if not txt:
        return None
    n = re.findall(r'(\d+(?:\.\d+)?)%', str(txt))
    return round(float(n[-1]) / 100, 4) if n else None


def rate_from_desc(d):
    m = re.search(r'(?:tỉ lệ|tỷ lệ|xác suất) phát động[^\d]{0,12}(\d+(?:\.\d+)?)%', d or '')
    return float(m.group(1)) / 100 if m else None


DEF_RATE = {'Chủ động': .40, 'Truy kích': .40, 'Chỉ huy': 1.0, 'Bị động': 1.0}
TYP = {'Active': 'Chủ động', 'Passive': 'Bị động', 'Command': 'Chỉ huy', 'Pursuit': 'Truy kích'}
QUA = {'Gold': 'Cam', 'Purple': 'Tím', 'SR': 'Tím'}
CAT = {'WEAPONY': 'Binh đao', 'STRATEGY': 'Mưu lược', 'ASSIST': 'Phụ trợ', 'DEFENSE': 'Phòng ngự',
       'HEALING': 'Hồi binh', 'DUAL': 'Lai'}

# ---------- tactics ----------
byzh = {s['nameCn']: s for s in S if s.get('nameCn')}
byvn = {}
for s in S:
    for k in [s.get('nameViOfficial'), s.get('nameVi')] + (s.get('aliases') or []):
        if k:
            byvn.setdefault(fold(k), s)

D['SC'] = [c for c in D['SC'] if c.get('src') != 'wiki']
seen = set()
for c in D['SC']:
    w = byzh.get(c.get('zh')) or byvn.get(fold(c['n']))
    for k in ('rate', 'r', 'rEst', 'wiki'):
        c.pop(k, None)
    if w:
        seen.add(id(w))
        c['wiki'] = w.get('slug') or w.get('id')
        if w.get('launchChance'):
            c['rate'] = w['launchChance']
            c['r'] = rmax(w['launchChance'])
    if 'r' not in c:
        r = rate_from_desc(c.get('d'))
        c['r'] = r if r else DEF_RATE.get(c.get('t'), .4)
        c['rEst'] = 1
    if 'Chuẩn bị' in (c.get('d') or '') and c.get('t') == 'Chủ động':
        c['prep'] = 1

names = {fold(c['n']) for c in D['SC']}
added = 0
for s in S:
    if id(s) in seen or not s.get('descriptionVi') or not TYP.get(s.get('type')):
        continue
    n = s.get('nameViOfficial') or s.get('nameVi')
    if not n or fold(n) in names or re.match(r'^[A-Za-z ]+$', n):
        continue
    names.add(fold(n))
    d = s['descriptionVi'].replace('→', '–').replace(' ST ', ' sát thương ').replace('ST Binh Đao', 'sát thương binh đao').replace('ST Mưu Lược', 'sát thương mưu lược')
    e = {'n': n, 'zh': s.get('nameCn', ''), 'q': QUA.get(s.get('quality'), ''), 't': TYP[s['type']],
         'sp': [CAT[s['category']]] if s.get('category') in CAT else [], 'vn': True, 'tr': False, 'd': d,
         'cnt': s.get('count') or 0, 'src': 'wiki', 'wiki': s.get('slug') or s.get('id'), 'ss': s.get('season') or ''}
    if s.get('launchChance'):
        e['rate'] = s['launchChance']; e['r'] = rmax(s['launchChance'])
    else:
        e['r'] = rate_from_desc(d) or DEF_RATE[e['t']]; e['rEst'] = 1
    D['SC'].append(e)
    added += 1

# ---------- innate ----------
TYP2 = {'chỉ huy': 'Chỉ huy', 'chủ động': 'Chủ động', 'bị động': 'Bị động', 'truy kích': 'Truy kích'}
inn = 0
for h in D['HC']:
    for k in ('ownRate', 'ownR'):
        h.pop(k, None)
    v = I.get(h.get('zh'))
    if not v:
        continue
    inn += 1
    if v.get('launchChance'):
        h['ownRate'] = v['launchChance']; h['ownR'] = rmax(v['launchChance'])
    if not h.get('own') and v.get('skillNameVi'):
        h['own'] = v['skillNameVi']
    if not h.get('ownDesc') and v.get('descriptionVi'):
        h['ownDesc'] = v['descriptionVi'].replace('→', '–')
    if not h.get('ownType') and v.get('type'):
        h['ownType'] = TYP2.get(v['type'].lower(), v['type'])

# ---------- Thao Lược ----------
# Sources
SRC = {
    'jym': 'jiaoyimao.com/news/191904 (05/2024)',
    'pp': 'wap.pp.cn/news/470452 (03/2024)',
    'tb': 'tieba.baidu.com/p/9067081280 (trích qua kết quả tìm kiếm)',
    'gl': 'Tổng hợp bài hướng dẫn (youxibao, 7723, 17173)',
    'wiki': 'wikimdth2.netlify.app (tên CN/VN/EN, 06/11/2026)',
}
# m: modifiers the simulator understands (fractions):
#  dmg dmgB dmgM dmgAct  +x sát thương ; rate +x tỉ lệ chủ động (mọi chủ động của tướng); rateOdd chỉ hiệp lẻ; rate3 chỉ 3 hiệp đầu
#  skRate {chiêu: tỉ lệ tuyệt đối}; skCoef {chiêu: hệ số nhân}; stAbs {trạng thái: xác suất tuyệt đối}; stMul {trạng thái: nhân}
#  heal (nhân thêm vào hồi binh: -0.3 = giảm 30%); taken -x sát thương phải nhận; crit / mcrit +x Hội Tâm / Kỳ Mưu
#  counter +x Phản Kích; combo +x Liên Kích; st {Võ|Trí|Thống|Tốc: +n}; vsDeb +x sát thương lên mục tiêu có bất lợi
#  stackM {'per':.01,'max':8}; debAmp {'per':.01,'max':4}; shield n lớp Chống Đỡ đầu trận; aoeDeb 1 (bất lợi của bản thân đánh toàn địch)
#  teamM +x Kỳ Mưu cả đội; prep +n hiệp chuẩn bị cho skPrep; trade 1 = có đánh đổi
TL = []


def tl(n, zh, kind, q, hero, eff, stat, cond, tgt, fit, src, ok, m=None, note='', en='', ver='S1'):
    TL.append({k: v for k, v in dict(n=n, zh=zh, en=en, kind=kind, q=q, hero=hero, eff=eff, stat=stat, cond=cond,
                                     tgt=tgt, fit=fit, ver=ver, src=src, ok=ok, m=m or {}, note=note).items() if v not in ('', None, [], {})})


R, T = 'Riêng (Kim Thư)', 'Thường'
tl('Mạnh Đức Tân Thư (thượng)', '孟德新书·上卷', R, 'Vàng', 'Tào Tháo', ['Tăng 5% sát thương của mọi chiến pháp chủ động.'], '+5% sát thương chủ động', 'Cả trận', 'Bản thân', ['Tào Tháo'], ['jym', 'pp'], 1, {'dmgAct': .05})
tl('Mạnh Đức Tân Thư (hạ)', '孟德新书·下卷', R, 'Vàng', 'Tào Tháo', ['Đồng minh Thống cao nhất +10% tỉ lệ Phản Kích.', 'Đồng minh Võ cao nhất +10% sát thương đánh thường.'], '+10% Phản Kích, +10% đánh thường', 'Cả trận', 'Đồng minh Thống / Võ cao nhất', ['Tào Tháo'], ['jym', 'pp'], 1, {'allyCounter': .10, 'allyNA': .10})
tl('Kỳ Sách', '奇策', R, 'Vàng', 'Tuân Du', ['Tăng 10% tỉ lệ phát động chiến pháp của bản thân.', 'Ưu tiên đặt hiệu ứng khống chế (nguồn 1: +20% xác suất khống chế).'], '+10% tỉ lệ phát động', 'Cả trận', 'Bản thân', ['Tuân Du'], ['jym', 'pp'], 0, {'rate': .10}, 'Hai nguồn lệch nhau về phần +20% khống chế.')
tl('Thập Thắng Luận', '十胜论', R, 'Vàng', 'Quách Gia', ['Nguồn 2: sau khi nhận buff/debuff từ đồng minh, 60% xoá 1 hiệu ứng bất lợi ngẫu nhiên.', 'Nguồn 1: giảm 12% sát thương nhận từ chiến pháp chủ động.'], 'Giải bất lợi 60% / −12% sát thương chủ động', 'Khi nhận hiệu ứng', 'Bản thân', ['Quách Gia'], ['jym', 'pp'], 0, {'cleanse': .6}, 'Hai nguồn mô tả hai hiệu ứng khác nhau.')
tl('Phục Hán', '复汉', R, 'Vàng', 'Tuân Úc', ['Cả đội +6% tỉ lệ Kỳ Mưu.'], '+6% Kỳ Mưu toàn đội', 'Cả trận', 'Toàn đội', ['Tuân Úc'], ['jym', 'pp'], 1, {'teamM': .06})
tl('Ngự Chiến', '御战', R, 'Vàng', 'Điển Vi', ['+7% Phá Giáp, +10% sát thương Phản Kích.'], '+7% Phá Giáp, +10% Phản Kích', 'Cả trận', 'Bản thân', ['Điển Vi'], ['pp'], 0, {'counterDmg': .10, 'pierce': .07})
tl('Chiết Võ', '折武', R, 'Vàng', 'Điển Vi', ['+10 Võ Lực, +20% sát thương Phản Kích.'], '+10 Võ, +20% Phản Kích', 'Cả trận', 'Bản thân', ['Điển Vi'], ['pp'], 0, {'st': {'Võ': 10}, 'counterDmg': .20})
tl('Quốc Chí Hán Thư', '国志汉书', R, 'Vàng', 'Lưu Bị', ['Nếu đội chưa kích hoạt thưởng phe, cả đội nhận 50% thưởng phe Thục.'], '50% thưởng phe Thục', 'Đầu trận', 'Toàn đội', ['Lưu Bị'], ['jym', 'pp'], 1)
tl('Nhân Nghĩa Luận', '仁义论', R, 'Vàng', 'Lưu Bị', ['Tướng có duyên kích hoạt nhận thêm 9% hồi binh và giảm sát thương nhận.'], '+9% hồi binh nhận', 'Có duyên', 'Tướng có duyên', ['Lưu Bị'], ['pp'], 0, {'teamHealIn': .09})
tl('Vương Dự', '王预', R, 'Vàng', 'Quan Vũ', ['Sau khi nhận sát thương mưu lược, 50% tăng 4% tỉ lệ chủ động của bản thân trong 2 hiệp, cộng tối đa 2 lần.'], '+4–8% tỉ lệ chủ động', 'Khi nhận mưu lược', 'Bản thân', ['Quan Vũ'], ['pp'], 0, {'rate': .05})
tl('Thủy Sư', '水师', R, 'Vàng', 'Quan Vũ', ['Trước khi gây binh đao, 50% đặt Lũ Lụt; mục tiêu đã có Lũ Lụt thì đòn đó +6% sát thương.'], '50% Lũ Lụt, +6% sát thương', 'Mỗi đòn binh đao', 'Mục tiêu', ['Quan Vũ'], ['pp'], 0, {'dmgB': .04, 'onHitSt': ['Lũ Lụt', .5]})
tl('Tân Đình Hầu Đao Minh', '新亭侯刀铭', R, 'Vàng', 'Trương Phi', ['Địch Lại Vạn Người phát động 100%.', 'Đổi lại: xác suất Kinh Sợ còn 12%, hệ số binh đao giảm 35%.'], '100% phát động; −35% hệ số; Kinh Sợ 12%', 'Cả trận', 'Bản thân', ['Trương Phi'], ['jym', 'pp'], 1, {'ownRate': 1.0, 'ownCoef': .65, 'stAbs': {'Kinh Sợ': .12}, 'trade': 1}, 'Số liệu đánh đổi chỉ nguồn 1 có.')
tl('Thích Binh', '释兵', R, 'Vàng', 'Trương Phi', ['Địch Lại Vạn Người cần thêm 1 hiệp chuẩn bị, nhưng hệ số binh đao và xác suất uy hiếp tăng.'], 'Chậm 1 hiệp, mạnh hơn', 'Cả trận', 'Bản thân', ['Trương Phi'], ['pp'], 0, {'ownPrep': 1, 'ownCoef': 1.3, 'trade': 1}, 'Nguồn không ghi số; mô phỏng giả định +30% hệ số.')
tl('Xuất Sư Biểu', '出师表', R, 'Vàng', 'Gia Cát Lượng', ['Hiệp lẻ tăng Công Tâm, hiệp chẵn tăng hồi binh nhận.'], 'Công Tâm / hồi binh', 'Luân phiên hiệp', 'Bản thân', ['Gia Cát Lượng'], ['jym'], 0)
tl('Thần Dũng', '神勇', R, 'Vàng', 'Triệu Vân', ['+5% Né Tránh, +5% Đảo Qua.'], '+5% Né Tránh, +5% Đảo Qua', 'Cả trận', 'Bản thân', ['Triệu Vân'], ['pp'], 0, {'dodge': .05})
tl('Long Đảm', '龙胆', R, 'Vàng', 'Triệu Vân', ['Vào trận nếu Né Tránh dưới 35% thì +6% sát thương.'], '+6% sát thương', 'Né Tránh < 35%', 'Bản thân', ['Triệu Vân'], ['pp'], 0, {'dmg': .06})
tl('Kỵ Thuật', '骑术', R, 'Vàng', 'Mã Siêu', ['+15% sát thương Hội Tâm; truy kích mạnh hơn nhưng mỗi hiệp chỉ 1 lần.'], '+15% sát thương Hội Tâm', 'Cả trận', 'Bản thân', ['Mã Siêu'], ['pp'], 0, {'critDmg': .15, 'trade': 1})
tl('Thiết Kỵ Lệnh', '铁骑令', R, 'Vàng', 'Mã Siêu', ['Hiệp lẻ +10% tỉ lệ phát động chiến pháp của bản thân.'], '+10% tỉ lệ (hiệp lẻ)', 'Hiệp lẻ', 'Bản thân', ['Mã Siêu'], ['pp', 'wiki'], 0, {'rateOdd': .10})
tl('Đại Lược', '大略', R, 'Vàng', 'Tư Mã Ý', ['Giảm 4% hiệu quả thưởng phe của cả hai bên.'], '−4% thưởng phe hai bên', 'Đầu trận', 'Hai phe', ['Tư Mã Ý'], ['pp'], 0)
tl('Quỷ Đạo', '诡道', R, 'Vàng', 'Giả Hủ', ['Đầu hiệp 3 đặt Hỗn Loạn 2 hiệp lên 1 địch ngẫu nhiên.'], 'Hỗn Loạn hiệp 3', 'Hiệp 3', '1 địch', ['Giả Hủ'], ['pp'], 0, {'r3St': 'Hỗn Loạn'})
tl('Chiến Thư', '战书', R, 'Vàng', 'Hứa Chử', ['3 hiệp đầu +15% Hội Tâm.'], '+15% Hội Tâm (3 hiệp đầu)', '3 hiệp đầu', 'Bản thân', ['Hứa Chử'], ['pp'], 0, {'crit3': .15})
tl('Chinh Nam Quyển Tông', '征南卷宗', R, 'Vàng', 'Hứa Chử', ['+5% tỉ lệ truy kích, +12% sát thương truy kích.'], '+5% tỉ lệ, +12% sát thương truy kích', 'Cả trận', 'Bản thân', ['Hứa Chử'], ['pp'], 0, {'pursRate': .05, 'pursDmg': .12})
tl('Võ Liệt', '武烈', R, 'Vàng', 'Tôn Kiên', ['Sát thương binh đao từ chiến pháp của bản thân được cộng thêm theo Thống Lĩnh.'], 'Binh đao theo Thống', 'Cả trận', 'Bản thân', ['Tôn Kiên'], ['jym', 'pp'], 0, {'dmgB': .06})
tl('Đông Quan Hán Ký', '东观汉记', R, 'Vàng', 'Tôn Quyền', ['Nếu là tướng Võ cao nhất đội, +10% sát thương.'], '+10% sát thương', 'Võ cao nhất đội', 'Bản thân', ['Tôn Quyền'], ['pp'], 0, {'dmgIfTop': ['Võ', .10]})
tl('Hậu Chủ', '后主', R, 'Vàng', 'Tôn Quyền', ['Nếu là tướng Trí cao nhất đội, +11% sát thương.'], '+11% sát thương', 'Trí cao nhất đội', 'Bản thân', ['Tôn Quyền'], ['pp'], 0, {'dmgIfTop': ['Trí', .11]})
tl('Bá Vương Truyện', '霸王传', R, 'Vàng', 'Tôn Sách', ['Hiệp lẻ, sau khi phát động chủ động thì xoá 1 hiệu ứng bất lợi ngẫu nhiên.'], 'Giải 1 bất lợi', 'Hiệp lẻ', 'Bản thân', ['Tôn Sách'], ['jym', 'pp'], 1, {'cleanse': .5})
tl('Vô Cụ', '无惧', R, 'Vàng', 'Tôn Sách', ['Hiệp lẻ, sau khi phát động chủ động thành công, 55% đặt Sợ Hãi 2 hiệp lên 1 địch ngẫu nhiên.'], '55% Sợ Hãi', 'Hiệp lẻ', '1 địch', ['Tôn Sách'], ['pp'], 0, {'actSt': ['Sợ Hãi', .55]})
tl('Võ Nữ Truyện', '武女传', R, 'Vàng', 'Tôn Thượng Hương', ['+12% tỉ lệ Liên Kích.'], '+12% Liên Kích', 'Cả trận', 'Bản thân', ['Tôn Thượng Hương'], ['jym', 'pp'], 1, {'combo': .12})
tl('Quan Văn', '官文', R, 'Vàng', 'Tiểu Kiều', ['Mỗi hiệp, lần hồi binh đầu tiên của tướng nữ gây thêm mưu lược lên 1 địch ngẫu nhiên.'], 'Thêm mưu lược sau hồi binh', 'Mỗi hiệp', '1 địch', ['Tiểu Kiều'], ['jym', 'pp'], 0, {'healHit': .5})
tl('Công Cẩn Tín', '公瑾信', R, 'Vàng', 'Tiểu Kiều', ['+35% tỉ lệ phát động chiến pháp (nguồn 1: +20%).', 'Đổi lại: hệ số hồi binh −30% (nguồn 1: −75%), hiệu quả Suy Yếu còn 50%.'], '+35% tỉ lệ; −30% hồi; Suy Yếu ×0,5', 'Cả trận', 'Bản thân', ['Tiểu Kiều'], ['pp', 'jym'], 0, {'rate': .35, 'heal': -.30, 'weakMul': .5, 'trade': 1}, 'Hai nguồn lệch số; dùng số nguồn 2 vì khớp mô tả có Suy Yếu.')
tl('Tương Tư Văn Phú', '相思文赋', R, 'Vàng', 'Đại Kiều', ['Hiệu ứng bất lợi từ chiến pháp của bản thân đánh lên toàn địch.', 'Đổi lại: hệ số hồi binh −50%.'], 'Bất lợi lên toàn địch; −50% hồi', 'Cả trận', 'Toàn địch', ['Đại Kiều'], ['pp'], 0, {'aoeDeb': 1, 'heal': -.50, 'trade': 1})
tl('Vương Thần', '王臣', R, 'Vàng', 'Đổng Trác', ['+30 Thống Lĩnh; tự mang đoạt Thống từ địch hoặc đồng minh Thống cao nhất, lượng đoạt tăng (nguồn 1: 100%).'], '+30 Thống', 'Cả trận', 'Bản thân', ['Đổng Trác'], ['jym', 'pp'], 1, {'st': {'Thống': 30}})
tl('Tí Hộ', '庇护', R, 'Vàng', 'Lý Nho', ['Vào trận nhận 2 lớp Chống Đỡ; +12 Thống Lĩnh.'], '2 lớp Chống Đỡ, +12 Thống', 'Đầu trận', 'Bản thân', ['Lý Nho'], ['jym', 'pp'], 1, {'shield': 2, 'st': {'Thống': 12}})
tl('Khiếu Trận', '叫阵', R, 'Vàng', 'Lữ Bố', ['Đầu hiệp 2 đấu tay đôi một lần với địch Võ cao nhất (nguồn 1: kèm giảm sát thương binh đao nhận).'], 'Đấu tay đôi hiệp 2', 'Hiệp 2', 'Địch Võ cao nhất', ['Lữ Bố'], ['jym', 'pp'], 0, {'r2Duel': 1})
tl('Vô Song', '无双', R, 'Vàng', 'Lữ Bố', ['+20% tỉ lệ Phản Kích (nguồn 1: kèm giảm sát thương binh đao nhận).'], '+20% Phản Kích', 'Cả trận', 'Bản thân', ['Lữ Bố'], ['jym', 'pp'], 0, {'counter': .20})
tl('Huyết Thư', '血书', R, 'Vàng', 'Lữ Bố', ['Đổi 8% Thống Lĩnh thành Võ Lực.'], '8% Thống → Võ', 'Cả trận', 'Bản thân', ['Lữ Bố'], ['pp'], 0, {'cmd2war': .08})
tl('Tương Liên', '相怜', R, 'Vàng', 'Điêu Thuyền', ['Cuối mỗi hiệp, đồng minh Võ cao nhất +9% Phá Giáp trong 1 hiệp.'], '+9% Phá Giáp cho đồng minh', 'Cuối hiệp', 'Đồng minh Võ cao nhất', ['Điêu Thuyền'], ['pp'], 0, {'allyPierce': .09})
tl('Họa Thủy', '祸水', R, 'Vàng', 'Điêu Thuyền', ['Sát thương chuẩn từ chiến pháp của bản thân −50%.', 'Cuối mỗi hiệp, đồng minh Võ cao nhất +30% Liên Kích trong 1 hiệp.'], '−50% sát thương chuẩn; +30% Liên Kích đồng minh', 'Cuối hiệp', 'Đồng minh Võ cao nhất', ['Điêu Thuyền'], ['pp'], 0, {'dmg': -.25, 'allyCombo': .30, 'trade': 1})
# Exclusive books named on the wiki without numbers
for hero, n, zh in [('Chu Du', 'Hỏa Kế', '火计'), ('Hoàng Cái', 'Kiên Quyết', '坚决'), ('Chân Lạc', 'Lạc Thần Phú (Thượng)', '洛神赋·上卷'),
                    ('Chân Lạc', 'Lạc Thần Phú (Hạ)', '洛神赋·下卷'), ('Chu Thái', 'Bất Khuất', '不屈'), ('Chu Thái', 'Lịch Chiến', '历战'),
                    ('Lỗ Túc', 'Trị Quốc Luận', '治国论'), ('Lỗ Túc', 'Tháp Thượng Sách', '榻上策'), ('Lục Tốn', 'Phần Lương', '焚粮'),
                    ('Lục Tốn', 'Phần Doanh', '焚营'), ('Pháp Chính', 'Văn Thao', '文韬'), ('Quan Vũ', 'Ngạo Thượng', '傲上'), ('Trần Cung', 'Luận Võ', '论武')]:
    tl(n, zh, R, 'Vàng', hero, [], '', '', '', [hero], ['wiki'], 0, note='Chưa có số liệu hiệu ứng.')

# Generic books: numbers only where a source states them
GEN = {
    'Lệ Tâm': (['3 hiệp đầu +5% tỉ lệ phát động chiến pháp chủ động.'], '+5% tỉ lệ chủ động', '3 hiệp đầu', 'Bản thân', {'rate3': .05}),
    'Thời Lợi': (['+8% sát thương lên mục tiêu đang có hiệu ứng bất lợi.'], '+8% sát thương', 'Mục tiêu có bất lợi', 'Bản thân', {'vsDeb': .08}),
    'Đoạt Kế': (['Mỗi lần gây sát thương, sát thương mưu lược +1%, tối đa 8 lớp.'], '+1%/lớp mưu lược, tối đa 8', 'Sau mỗi đòn', 'Bản thân', {'stackM': {'per': .01, 'max': 8}}),
    'Địch Dũng': (['Cả đội gây binh đao thì mục tiêu nhận thêm 1% sát thương, cộng tối đa 4 lần.'], '+1–4% sát thương mục tiêu nhận', 'Sau đòn binh đao', 'Mục tiêu', {'debAmp': {'per': .01, 'max': 4}}),
    'Cơ Động': (['Tăng khoảng 3% tỉ lệ phát động chủ động (nguồn không rõ ràng).'], '+3% tỉ lệ chủ động (?)', 'Cả trận', 'Bản thân', {'rate': .03}),
}
GSRC = {'Lệ Tâm': ['gl'], 'Thời Lợi': ['gl'], 'Đoạt Kế': ['gl'], 'Địch Dũng': ['tb'], 'Cơ Động': ['gl']}
s = open(f'{W}/rules__binh_thu_langpack.js', encoding='utf-8').read()
LP = json.loads(s[s.index('=', s.index('MDTH_DATA[')) + 1:].rstrip().rstrip(';'))
for g in LP['generic']:
    n = g['han_viet']
    if n in GEN:
        eff, stat, cond, tgt, m = GEN[n]
        tl(n, g['cn'], T, 'Tím', '', eff, stat, cond, tgt, [], GSRC[n], 0, m, en=g['en'])
    else:
        tl(n, g['cn'], T, 'Tím', '', [], '', '', '', [], ['wiki'], 0, en=g['en'], note='Chưa có số liệu hiệu ứng.')
EN = {e['han_viet']: e['en'] for e in LP['exclusive']}
for t in TL:
    if not t.get('en') and t['n'] in EN:
        t['en'] = EN[t['n']]

# ---------- Bảng tổng hợp thao lược (bảng của người dùng) ----------
# Nguồn chính cho hiệu ứng: sources/thao_luoc.csv (UTF-8, gộp từ xlsx 2 sheet Vàng chuyên thuộc / Tím thiện bản).
# Cột: Phẩm chất, Tên Hán Việt, Tên gốc, Tướng sở hữu (chỉ Vàng), Nhóm, Hiệu ứng, Ghi chú.
# Khóa nguồn vẫn là 'xlsx' để không đổi src trong data.json.
import csv
SRC['xlsx'] = 'Bảng tổng hợp thao lược của người dùng (sources/thao_luoc.csv, 12/2026)'
HCN = {h['n'].lower(): h['n'] for h in D['HC']}
HFIX = {'Gia Cát Lượng SP': 'SP Gia Cát Lượng', 'Chu Du SP': 'SP Chu Du', 'Tôn Kiên bản Quần': 'Tôn Kiên (Quần)'}


def hname(h):
    h = HFIX.get(h, h)
    return HCN.get(h.lower(), h)  # tên theo HC (khác hoa/thường), tướng chưa có trong HC giữ nguyên


XR = []
for c in csv.DictReader(open(f'{ROOT}/sources/thao_luoc.csv', encoding='utf-8-sig')):
    if not c.get('Tên Hán Việt'):
        continue
    hero = re.sub(r'\s*\(.*\)\s*$', '', c.get('Tướng sở hữu') or '').strip()
    XR.append(dict(q=c['Phẩm chất'].strip(), n=c['Tên Hán Việt'].strip(), zh=c['Tên gốc'].strip(), grp=c['Nhóm'].strip(),
                   eff=c['Hiệu ứng'].strip(), note=c['Ghi chú'].strip(),
                   hero=hname(hero)))

# Mô phỏng: hệ số đọc từ cột Hiệu ứng. Khóa (phẩm, tên, bản). Ngoài các khóa ở đầu phần TL còn có:
#  ph {p3|p4|odd|even|from4: {thuộc tính: x}} theo hiệp; fr / bk {...} khi bản thân ở hàng trước / sau
#  red redB redM redAct (giảm sát thương nhận: tổng / binh đao / mưu lược / chủ động+truy kích); healIn hồi nhận
#  leechB leechM (Đảo Qua / Công Tâm), crit mcrit, insight (Khám Phá), naDmg, pursRate pursDmg
#  vsFront +x lên mục tiêu hàng trước; z2w / w2z đổi % Trí↔Võ; ownRateAdd, ownStAdd cho chiến pháp tự mang
#  aura [[ai, thuộc tính, x]] ai: topW topZ topC front1 back1 o2 (2 đồng đội) team ; teamRedAct
#  r1St [trạng thái, 'all'|1]; turnSt [trạng thái, p]; actSt [trạng thái, p, 'all'?]; lowHeal [hệ số, giảm]; prepSkip p; noPurs
XM = {
    ('Vàng', 'Đông Quan Hán Ký'): {'aura': [['team', 'red', .03]]},
    ('Vàng', 'Hậu Chủ'): {'cleanse': 1},
    ('Vàng', 'Bá Vương Truyện'): {'cleanse': .65},
    ('Vàng', 'Vô Cụ'): {'actSt': ['Sợ Hãi', .4]},
    ('Vàng', 'Võ Nữ Truyện'): {'dmg': .05, 'combo': .12},
    ('Vàng', 'Công Cẩn Tín'): {'ownRateAdd': .15, 'heal': -.50, 'trade': 1},
    ('Vàng', 'Tương Tư Văn Phú'): {'aoeDeb': 1, 'heal': -.50, 'trade': 1},
    ('Vàng', 'Trị Quốc Luận'): {'red': .07, 'actSt': ['Cạn Lương', 1, 'all']},
    ('Vàng', 'Sơn Lâm Đoạt Ký'): {'redB': .05, 'leechB': .05},
    ('Vàng', 'Kiếp Thuật'): {'noPurs': 1, 'endNA': .3, 'trade': 1},
    ('Vàng', 'Hỏa Kế'): {},
    ('Vàng', 'Hổ Thần'): {'lowHeal': [2, .12]},
    ('Vàng', 'Khuyến Học'): {'redM': .06, 'ph': {'from4': {'s_z': 30}}},
    ('Vàng', 'Súc Lực'): {'ph': {'even': {'pursRate': .15}}},
    ('Vàng', 'Võ Liệt'): {'redB': .08},
    ('Vàng', 'Nghi Thành'): {'r1St': ['Lũ Lụt', 1], 'red': .03},
    ('Vàng', 'Nhân Nghĩa Luận'): {'teamHealIn': .08},
    ('Vàng', 'Vương Dự'): {'rate': .05},
    ('Vàng', 'Tân Đình Hầu Đao Minh'): {'ownRate': 1.0, 'ownCoef': .65, 'stAbs': {'Kinh Sợ': .12}, 'trade': 1},
    ('Vàng', 'Xuất Sư Biểu'): {'aura': [['team', 'dmg', .04], ['team', 'red', .04]]},
    ('Vàng', 'Trượng Kiếm Hành'): {'z2w': .25, 'dmgB': .10},
    ('Vàng', 'Văn Công'): {'ownCoef': 1.10},
    ('Vàng', 'Cung Thuật'): {'pursRate': .20, 'pursDmg': .20},
    ('Vàng', 'Thần Dũng'): {'dodge': .05, 'leechB': .05},
    ('Vàng', 'Thiết Kỵ Lệnh'): {'crit': .06, 'critDmg': .10},
    ('Vàng', 'Mã Thuật'): {'critDmg': .15, 'trade': 1},
    ('Vàng', 'Long Ngâm'): {'r1St': ['Sợ Hãi', 'all']},
    ('Vàng', 'Trung Liệt'): {'st': {'Thống': 15}, 'ownStAdd': .20},
    ('Vàng', 'Mạnh Đức Tân Thư (quyển thượng)'): {'aura': [['team', 'dmgAct', .05]]},
    ('Vàng', 'Mạnh Đức Tân Thư (quyển hạ)'): {'aura': [['team', 'naDmg', .05]]},
    ('Vàng', 'Chứng Nam Quyển Tông'): {'pursRate': .05, 'pursDmg': .12},
    ('Vàng', 'Chiến Thư'): {'ph': {'p3': {'crit': .15}}},
    ('Vàng', 'Chiết Võ'): {'st': {'Võ': 10}, 'counterDmg': .20},
    ('Vàng', 'Ngự Chiến'): {'counter': .10},
    ('Vàng', 'Thập Thắng Luận'): {'redAct': .12},
    ('Vàng', 'Trì Quân'): {'red': .08},
    ('Vàng', 'Phục Hán'): {'aura': [['topZ', 'mcrit', .06]]},
    ('Vàng', 'Cơ Biến'): {'st': {'Võ': 15}, 'rate': .03},
    ('Vàng', 'Tế Hà Luận'): {'aura': [['o2', 'pierce', .06], ['o2', 'insight', .06]]},
    ('Vàng', 'Phá Quân'): {'dmgAct': .06, 'pierce': .06},
    ('Vàng', 'Thần Tốc'): {'critDmg': .12},
    ('Vàng', 'Trí Dũng'): {'ownRateAdd': .05},
    ('Vàng', 'Thủ Đạo'): {'teamRedAct': .12},
    ('Vàng', 'Lạc Thần Phú (quyển thượng)'): {'heal': .10},
    ('Vàng', 'Lạc Thần Phú (quyển hạ)'): {'heal': .10},
    ('Vàng', 'Khiếu Trận'): {'redB': .07, 'r2Duel': 1},
    ('Vàng', 'Vô Song'): {'redB': .05, 'counter': .20},
    ('Vàng', 'Hồ Già Thập Bát Phách'): {'ownRateAdd': .10, 'heal': -.20, 'trade': 1},
    ('Vàng', 'Tí Hộ'): {'shield': 2, 'aura': [['o2', 'leechB', .06], ['o2', 'leechM', .06]]},
    ('Vàng', 'Thái Bình Đạo Pháp', 1): {'mcrit': .10, 'dmgM': .10},
    ('Vàng', 'Thái Bình Đạo Pháp', 2): {'dodge': .08},
    ('Vàng', 'Võ Thượng'): {'pursDmg': .10, 'pierce': .06, 'aura': [['topW', 'pursDmg', .10], ['topW', 'pierce', .06]]},
    ('Vàng', 'Võ Hạ'): {'red': .05},
    ('Vàng', 'Thanh Nang Kinh'): {'aura': [['team', 'dmg', .03]]},
    ('Vàng', 'Ngũ Cầm Hí'): {'aura': [['team', 'red', .03]]},
    ('Vàng', 'Tương Liên'): {'aura': [['topW', 'pierce', .09]]},
    ('Vàng', 'Họa Thủy'): {'aura': [['topW', 'combo', .30]]},
    ('Vàng', 'Vương Thần'): {'st': {'Thống': 30}},
    ('Vàng', 'Quốc Chí Hán Thư'): {'aura': [['o2', 'dmg', .06]]},
    ('Vàng', 'Ngạo Thượng'): {'dmg': .05},
    ('Vàng', 'Phi Tướng'): {'ownRateAdd': .25, 'noPurs': 1, 'trade': 1},
    ('Vàng', 'Lệ Huyền'): {'pursRate': .05, 'pursDmg': .05},
    ('Vàng', 'Long Trung Đối'): {'fr': {'red': .12}},
    ('Vàng', 'Giải Vây'): {'red': .05},
    ('Vàng', 'Trí Diễm'): {'dmgM': .06},
    ('Vàng', 'Quyền Lược'): {'ownRateAdd': .10},
    ('Vàng', 'Phần Doanh'): {'leechM': .05},
    ('Vàng', 'Luận Võ'): {'aura': [['topW', 'dmg', .06]]},
    ('Vàng', 'Văn Thao'): {'aura': [['team', 'redB', .05]]},
    ('Vàng', 'Đại Lược'): {'red': .05},
    ('Vàng', 'Đồng Đăng'): {'redM': .06},
    ('Vàng', 'Hán Nữ Truyện'): {'dodge': .14},
    ('Vàng', 'Bất Khuất'): {'redB': .06},
    ('Vàng', 'Thư Tá'): {'pursRate': .07},
    ('Vàng', 'Hổ Uy'): {'r1St': ['Sợ Hãi', 'all']},
    ('Vàng', 'Liên Tập'): {'aura': [['team', 'combo', .08]]},
    ('Vàng', 'Sóc Huyết Thư'): {'fr': {'red': .05}},
    ('Vàng', 'Bảo Nam Cảnh Thư'): {'fr': {'red': .05}},
    ('Vàng', 'Hỏa Duệ Tuyệt Nhận'): {'vsDeb': .06},
    ('Vàng', 'Thảo Nghịch Toàn Thư'): {'dmgB': .07},
    ('Vàng', 'Vu Y Cổ Quyển'): {'red': .05},
    ('Vàng', 'Lưu Tinh Chùy Phổ'): {'pursRate': .05},
    ('Tím', 'Vương Đạo'): {'dmg': .05},
    ('Tím', 'Thời Lợi'): {'vsDeb': .08},
    ('Tím', 'Huyền Cơ'): {'bk': {'dmg': .06}},
    ('Tím', 'Quân Tranh'): {'vsFront': .08},
    ('Tím', 'Cơ Động'): {'rate': .03},
    ('Tím', 'Quỷ Mưu'): {'dmgAct': .08},
    ('Tím', 'Lệ Tâm'): {'ph': {'p3': {'rate': .05}}},
    ('Tím', 'Lâm Thời'): {'red': .03},
    ('Tím', 'Tị Hiểm'): {'red': .035},
    ('Tím', 'Binh Tình'): {'ph': {'p4': {'red': .06}}},
    ('Tím', 'Thụ Thế'): {'bk': {'red': .04}},
    ('Tím', 'Thủ Thổ'): {'fr': {'red': .04}},
    ('Tím', 'Ninh Thổ'): {'fr': {'red': .04}},
    ('Tím', 'Kỹ Nghệ'): {'dodge': .035},
    ('Tím', 'Kim Cổ'): {'ph': {'p4': {'dodge': .06}}},
    ('Tím', 'Thắng Mẫn'): {'fr': {'dodge': .04}},
    ('Tím', 'Địch Dũng'): {'debAmp': {'per': .01, 'max': 4}},
    ('Tím', 'Địch Mưu'): {'redM': .025},
    ('Tím', 'Hợp Mưu'): {'aura': [['topZ', 'dmg', .05]]},
    ('Tím', 'Tiên Dũng'): {'aura': [['topW', 'dmg', .05]]},
    ('Tím', 'Uy Soái'): {'aura': [['topC', 'red', .035]]},
    ('Tím', 'Lâm Phong'): {'aura': [['front1', 'red', .04]]},
    ('Tím', 'Đại Phá'): {'aura': [['back1', 'dmg', .055]]},
    ('Tím', 'Chiết Phong'): {'dmg': .02},
    ('Tím', 'Tuyên Uy'): {'aura': [['o2', 'leechB', .025]]},
    ('Tím', 'Tuyên Trí'): {'aura': [['o2', 'leechM', .025]]},
    ('Tím', 'Bị Chiến'): {'aura': [['o2', 'dmgB', .035]]},
    ('Tím', 'Trinh Thị'): {'aura': [['o2', 'dmgM', .035]]},
    ('Tím', 'Tị Dũng'): {'aura': [['o2', 'redB', .025]]},
    ('Tím', 'Kiếp Trí'): {'aura': [['o2', 'redM', .025]]},
    ('Tím', 'Văn Võ'): {'w2z': .12},
    ('Tím', 'Kiêm Tư'): {'z2w': .12},
    ('Tím', 'Tiên Cơ'): {'prepSkip': .20},
    ('Tím', 'Vạn Toàn'): {'dmgAct': .04},
    ('Tím', 'Tác Chiến'): {'dmgB': .065},
    ('Tím', 'Thắng Chiến'): {'ph': {'p4': {'dmgB': .09}}},
    ('Tím', 'Cửu Chiến'): {'dmgB': .06},
    ('Tím', 'Binh Đạo'): {'ph': {'odd': {'dmgB': .099}}},
    ('Tím', 'Địch Phúc'): {'crit': .03},
    ('Tím', 'Phân Địch'): {'ph': {'odd': {'crit': .055}}},
    ('Tím', 'Địch Âm'): {'ph': {'p3': {'crit': .05}}},
    ('Tím', 'Cộng Địch'): {'st': {'Võ': 8}},
    ('Tím', 'Phá Địch'): {'pierce': .05},
    ('Tím', 'Đắc Thế'): {'pierce': .04},
    ('Tím', 'Tá Thế'): {'ph': {'odd': {'pierce': .08}}},
    ('Tím', 'Địch Võ'): {'fr': {'dmg': .055}},
    ('Tím', 'Nguyên Quan'): {'leechB': .04},
    ('Tím', 'Cô Quân'): {'ph': {'odd': {'leechB': .07}}},
    ('Tím', 'Võ Lược'): {'naDmg': .08},
    ('Tím', 'Võ Phong'): {'ph': {'p4': {'naDmg': .12}}},
    ('Tím', 'Tập Khí'): {'naDmg': .09},
    ('Tím', 'Tuyệt Đạo'): {'red': .04},
    ('Tím', 'Đột Đấu'): {'pursRate': .035},
    ('Tím', 'Đột Chiến'): {'pursDmg': .07},
    ('Tím', 'Tật Chiến'): {'ph': {'p4': {'pursDmg': .095}}},
    ('Tím', 'Tật Đấu'): {'ph': {'p4': {'pursRate': .05}}},
    ('Tím', 'Mạn Chiến'): {'pursRate': .03},
    ('Tím', 'Mạn Đấu'): {'pursDmg': .06},
    ('Tím', 'Lâm Dũng'): {'red': .02},
    ('Tím', 'Hợp Chiến'): {'redB': .055},
    ('Tím', 'Tiên Chiến'): {'ph': {'p4': {'redB': .09}}},
    ('Tím', 'Mưu Chiến'): {'redM': .055},
    ('Tím', 'Diên Trí'): {'ph': {'even': {'redM': .09}}},
    ('Tím', 'Lệ Quân'): {'heal': .06},
    ('Tím', 'Luyện Sĩ'): {'st': {'Thống': 15}},
    ('Tím', 'Liệu Địch'): {'dmgM': .06},
    ('Tím', 'Kỳ Trí'): {'ph': {'from4': {'dmgM': .10}}},
    ('Tím', 'Đoạt Kế'): {'stackM': {'per': .01, 'max': 8}},
    ('Tím', 'Tâm Lợi'): {'ph': {'even': {'dmgM': .09}}},
    ('Tím', 'Tam Thính'): {'mcrit': .03},
    ('Tím', 'Mưu Phục'): {'ph': {'even': {'mcrit': .055}}},
    ('Tím', 'Hậu Cơ'): {'mcrit': .04},
    ('Tím', 'Lược Địa'): {'insight': .03},
    ('Tím', 'Mưu Lệnh'): {'leechM': .04},
    ('Tím', 'Uy Trí'): {'ph': {'even': {'leechM': .07}}},
    ('Tím', 'Trị Binh'): {'healIn': .06},
    ('Tím', 'Quân Dụng'): {'fr': {'healIn': .08}},
    ('Tím', 'Võ Liệt'): {'aura': [['topW', 'counter', .08]]},
    ('Tím', 'Phân Hợp'): {'counter': .08},
    ('Tím', 'Phân Trị'): {'red': .03},
    ('Tím', 'Binh Lệnh'): {'aura': [['o2', 'shield', 1]]},
}
# Số gần đúng (hiệu ứng cộng dồn hoặc có điều kiện được quy về trung bình 8 hiệp)
APPROX = {'Cửu Chiến', 'Tập Khí', 'Tuyệt Đạo', 'Lâm Dũng', 'Lâm Thời', 'Phân Trị', 'Địch Mưu', 'Hậu Cơ', 'Mạn Chiến', 'Mạn Đấu',
          'Cộng Địch', 'Đắc Thế', 'Chiết Phong', 'Vạn Toàn', 'Vương Dự', 'Trượng Kiếm Hành', 'Cung Thuật', 'Thái Bình Đạo Pháp',
          'Võ Hạ', 'Thanh Nang Kinh', 'Ngũ Cầm Hí', 'Nghi Thành', 'Bá Vương Truyện', 'Lạc Thần Phú (quyển thượng)', 'Lạc Thần Phú (quyển hạ)',
          'Đông Quan Hán Ký', 'Hậu Chủ', 'Võ Liệt', 'Quốc Chí Hán Thư', 'Xuất Sư Biểu', 'Mạnh Đức Tân Thư (quyển hạ)', 'Ngự Chiến',
          'Ngạo Thượng', 'Lệ Huyền', 'Luận Võ', 'Văn Thao', 'Hỏa Duệ Tuyệt Nhận', 'Vô Cụ', 'Giải Vây'}
# Tên/chữ Hán lệch giữa bảng và dữ liệu cũ
XALIAS = {'证南卷宗': '征南卷宗', '马术': '骑术'}
# Chỗ bảng xlsx khác nguồn cũ (giữ ghi chú cho người đọc)
XCONF = {
    'Đông Quan Hán Ký': 'Nguồn pp/jym ghi bản cũ (võ lực cao nhất đội: +10–12% sát thương); bảng dùng bản cập nhật 11/09/2024.',
    'Hậu Chủ': 'Nguồn pp/jym ghi bản cũ (trí lực cao nhất đội: +11–12% sát thương); bảng dùng bản cập nhật 31/07/2024.',
    'Vô Cụ': 'Nguồn pp ghi 55%, bản trước 60% hiệp lẻ; bảng dùng bản cập nhật 24/12/2025 (40%, mọi hiệp).',
    'Công Cẩn Tín': 'Nguồn pp ghi +35% / −30% hồi, bản trước +20% / −75%; bảng dùng bản cập nhật 04/02/2026 (+15% / −50%).',
    'Thiết Kỵ Lệnh': 'Nguồn pp ghi +10% tỉ lệ phát động hiệp lẻ, bản trước +12% Hội Tâm hiệp lẻ; bảng dùng bản cập nhật 31/07/2024.',
    'Thập Thắng Luận': 'Nguồn pp mô tả giải bất lợi 60%; bảng (khớp jym) ghi −12% sát thương chủ động/truy kích.',
    'Nhân Nghĩa Luận': 'Nguồn pp ghi +9% hồi nhận; bảng ghi +8% hồi nhận, −3% sát thương nhận.',
    'Họa Thủy': 'Bản cũ có Bế Nguyệt −50% sát thương; bảng cập nhật 24/06/2025 đã bỏ phần trừ này.',
    'Hỏa Kế': 'Bản cũ: 60% đặt Hỏa Công mỗi hiệp. Bản mới (Chế Thắng) chưa mô phỏng được.',
}


def zkey(z):
    z = re.sub(r'[\s·・]', '', z or '')
    return XALIAS.get(z, z)


# Tự mang -> tướng (để gán tướng cho Kim Thư mới): chữ Hán chiến pháp tự mang trong ngoặc ở cột Hiệu ứng
OWNZ = {}
SCZ = {c.get('zh'): c['n'] for c in D['SC'] if c.get('zh')}
for h in D['HC']:
    if h.get('own'):
        for z, n in SCZ.items():
            if n == h['own']:
                OWNZ[z] = h['n']
for v in I.values():
    if v.get('skillNameZh') and v.get('heroNameVi'):
        OWNZ[v['skillNameZh']] = v['heroNameVi']
LPH = {zkey(e['cn']): e['hero'] for e in LP['exclusive']}
WH = {x['nameEn']: x['nameVi'] for x in json.load(open(f'{W}/heroes.json', encoding='utf-8'))}
XHERO = {}  # nay lấy từ cột Tướng sở hữu (r['hero'])

ver = Counter()
seen = set()
xadd = xupd = 0
for r in XR:
    kind = R if r['q'] == 'Vàng' else T
    ver[(r['q'], r['n'])] += 1
    v = ver[(r['q'], r['n'])]
    m = XM.get((r['q'], r['n'], v), XM.get((r['q'], r['n'])))
    z = zkey(r['zh'])
    multi = 'bản' in r['note'] and 'cùng tên' in r['note']
    cand = [t for t in TL if t['kind'] == kind and id(t) not in seen and (zkey(t.get('zh')) == z or fold(t['n']) == fold(r['n']))]
    t = cand[0] if cand and not multi else None
    if t is None and multi and v == 1:
        t = cand[0] if cand else None
    if t is None:
        hero = ''
        if kind == R:
            hero = r.get('hero') or WH.get(LPH.get(z, ''), '')
            if not hero:
                for oz in re.findall(r'\(([^)]+)\)', r['eff']):
                    if oz in OWNZ:
                        hero = OWNZ[oz]
                        break
        n = r['n'] + (f' ({v})' if multi else '')
        tl(n, r['zh'], kind, r['q'], hero, [], '', '', '', [hero] if hero else [], [], 0)
        t = TL[-1]
        xadd += 1
    else:
        xupd += 1
    seen.add(id(t))
    old = [e for e in t.get('eff', []) if e]
    if old and t.get('src') != ['wiki']:
        t['alt'] = old
    t['eff'] = [r['eff']]
    t['grp'] = r['grp']
    t['q'] = r['q']
    t['src'] = sorted(set(t.get('src', [])) | {'xlsx'})
    t['zh'] = t.get('zh') or r['zh']
    if r.get('hero'):
        if t.get('hero') and t['hero'] != r['hero']:
            print('  tướng đổi:', t['n'], t['hero'], '->', r['hero'])
        t['hero'] = r['hero']
        t['fit'] = [r['hero']]
    if not t.get('hero') and kind == R:
        for oz in re.findall(r'\(([^)]+)\)', r['eff']):
            if oz in OWNZ:
                t['hero'] = OWNZ[oz]
                t['fit'] = [t['hero']]
                break
    # điều kiện / đối tượng / chỉ số: suy từ câu
    e = r['eff']
    cm = re.match(r'^([^:()]{3,70}):\s*', e)
    cp = re.match(r'^(Hiệp lẻ|Hiệp chẵn|Hiệp 1|Đầu hiệp 2|Đầu hiệp lẻ|\d hiệp đầu|Từ hiệp \d|Đầu trận|Đầu mỗi hiệp|Cuối mỗi hiệp|Mỗi hiệp)', e)
    t['cond'] = cm.group(1) if cm else cp.group(1) if cp else 'Cả trận'
    cl = [c.strip(' ,') for c in re.split(r'(?<!\d)[.;,](?!\d)\s*|:\s*', re.sub(r'\([^)]*\)', '', e)) if re.search(r'\d', c)]
    t['stat'] = '; '.join(cl)[:140] or t.get('stat', '')
    t['tgt'] = ('Toàn đội' if re.search(r'toàn quân ta|Toàn quân ta|toàn đội', e) else
                '2 đồng đội' if '2 đồng đội' in e else
                'Đồng đội' if re.search(r'[Đđ]ồng đội|Người .* quân ta|người ngẫu nhiên', e) else
                'Địch' if re.search(r'lên (1|toàn bộ) địch|địch ngẫu nhiên', e) and not re.search(r'bản thân', e) else 'Bản thân')
    if kind == R and not t.get('hero'):
        r['note'] = (r['note'] + ' ' if r['note'] else '') + 'Chưa rõ tướng sở hữu.'
    nt = [x for x in [t.get('note', '') if t.get('note') != 'Chưa có số liệu hiệu ứng.' and r['n'] not in XCONF else '', XCONF.get(r['n'], ''), r['note']] if x]
    if m is not None:
        if m:
            t['m'] = m
        else:
            t.pop('m', None)
        if m and r['n'] in APPROX:
            nt.append('Mô phỏng dùng số gần đúng (hiệu ứng cộng dồn/có điều kiện quy về trung bình).')
    t['note'] = ' '.join(dict.fromkeys(nt))
    if not t['note']:
        t.pop('note')
    t['ok'] = 1 if len(set(t['src']) - {'wiki'}) > 1 else 0

# Thao lược đã bị thay (Ghi chú "Thay cho X (...)"): bỏ khỏi thư viện
GONE = {re.sub(r'\s*\(.*', '', g).strip() for r in XR for g in re.findall(r'Thay cho ([^()]+)\(', r['note'])}
TL = [t for t in TL if not (t['kind'] == R and t['n'] in GONE and 'xlsx' not in t.get('src', []))]
print('  bỏ (đã bị thay):', sorted(GONE))

# Recommended heroes for generic books: who carries them in team data
use = {}
for x in D['L']:
    for h in x['heroes']:
        for b in re.split(r'[·/,]', h.get('books') or ''):
            b = b.strip()
            if b:
                use.setdefault(b, Counter())[h['n']] += 1
for t in TL:
    if t['kind'] == T and t['n'] in use:
        t['fit'] = [n for n, _ in use[t['n']].most_common(6)]
D['TL'] = TL
D['TLSRC'] = SRC

json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f"SC {len(D['SC'])} (+{added} wiki), rate known {sum(1 for c in D['SC'] if not c.get('rEst'))}, innate {inn}, TL {len(TL)} ({sum(1 for t in TL if t.get('m'))} có mô phỏng)")
