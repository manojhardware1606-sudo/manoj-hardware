"""Turn the OCR'd catalogue cells (ACS + Aexolla) into a clean, price-free product list.
Usage: python3 tools/label_catalogues.py <acs_cells_dir> <aexolla_cells_dir> <out.json>
Prices printed in the catalogues are never read into the output."""
import json, re, sys

FIX = [(r'\bAeng(?:e)?le?\b', 'Angle'), (r'\bAngular\b', 'Angle'), (r'\bAngel\b', 'Angle'), (r'\bCrunch\b', 'Crutch'),
       (r'\bcrutch\b', 'Crutch'), (r'Conceald', 'Concealed'), (r'\bUpar\b', 'Upper'), (r'\bBasing\b', 'Basin'),
       (r'\bmounter\b', 'Mounted'), (r'\bRob Hook\b', 'Robe Hook'), (r'\bToiler\b', 'Toilet'), (r'\bNozzel\b', 'Nozzle'),
       (r'\bOF\b', 'of'), (r'\bcock\b', 'Cock'), (r'\bbib\b', 'Bib'), (r'\bbody\b', 'Body'), (r'\bwall mixer\b', 'Wall Mixer'),
       (r'\bmixer\b', 'Mixer'), (r'(\d)\s*In\s*1', r'\1 in 1'), (r'(\d)in\s*1', r'\1 in 1'), (r'21n1', '2 in 1'), (r'in 1(?=[A-Za-z])', 'in 1 '), (r'\bWith\b', 'with'),
       (r'\bCenter Hole Table Mounted$', 'Centre Hole Table Mounted Mixer'), (r'\bCenter Hole$', 'Centre Hole Table Mounted Mixer'),
       (r'Long Body$', 'Long Body Bib Cock'), (r'High Neck$', 'High Neck Pillar Cock'), (r' Non Telephonic$', ' Non-Telephonic Wall Mixer'),
       (r'Wall Mixer Non-Telephonic Wall Mixer', 'Wall Mixer Non-Telephonic'), (r'Wall Mixer Crutch', 'Wall Mixer with Crutch'),
       (r'Exposed Parts Kit of', 'Exposed Parts Kit for'),
       (r'\s+', ' ')]
def tidy(s):
    for a, b in FIX: s = re.sub(a, b, s)
    return s.strip(' -|/')

def ocr_name(t):
    t = re.sub(r'MRP\s*[:;.]?\s*[\dIl|O,.]*', '', t)
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    code = None
    if lines and re.match(r'^[\dIlO]{3,4}[A-Z]?\b', lines[0]):
        code = re.match(r'^([\dIlO]{3,4}[A-Z]?)', lines[0]).group(1).replace('I', '1').replace('l', '1').replace('O', '0')
        lines = lines[1:]
    name = ' '.join(l for l in lines if re.search(r'[A-Za-z]{3}', l) and not re.search(r'[x×]\s*\d', l) and len(l) > 3)
    size = ' '.join(l for l in lines if re.search(r'\d+\s*["”]?\s*[x×]\s*\d', l))
    size = re.sub(r'(\d)1"', lambda m: m.group(1) + '"' if False else m.group(0), size)
    size = re.sub(r'\b(2|3)11"', r'\g<1>1"', size.replace('II', '11'))
    size = re.sub(r'\s*[x×]\s*', ' x ', size).strip()
    return code, tidy(name), size

# ---------------- ACS (read from the catalogue pages by eye; OCR only used for crops order) ----------------
ACS = {
 'Venna': ['2101 Bib Cock','2102 Long Body Bib Cock','2103 Pillar Cock','2104 Angle Cock','2105 2 in 1 Bib Cock','2106 2 Way Angle Cock',
           '2107 Sink Cock','2108 Swan Neck','2109 2 in 1 Wall Mixer','2110 Exposed Parts Kit of Concealed Stop Cock & Flush',
           '2111 Nozzle Bib Cock','2112 Washing Machine Bib Cock'],
 'Koyna': ['2601 Bib Cock','2602 Long Body Bib Cock','2603 Pillar Cock','2604 Angle Cock','2605 Sink Cock','2606 Swan Neck',
           '2607 Sink Mixer Wall Mounted','2608 2 Way Angle Cock','2609 2 in 1 Bib Cock','2610 Centre Hole Table Mounted Mixer',
           '2611 2 in 1 Wall Mixer','2612 Exposed Parts Kit of Concealed Stop Cock & Flush'],
 'Warna': ['2301 Bib Cock','2302 Long Body Bib Cock','2303 Pillar Cock','2304 Angle Cock','2305 Sink Cock','2306 Swan Neck',
           '2307 2 Way Angle Cock','2308 2 in 1 Bib Cock','2309 Centre Hole Table Mounted Mixer','2310 2 in 1 Wall Mixer',
           '2311 Exposed Parts Kit of Concealed Stop Cock & Flush','2312 Washing Machine Bib Cock','2313 Nozzle Bib Cock'],
 'Penna': ['1901 Bib Cock Body','1902 Long Body Bib Cock','1903 Pillar Cock Body','1904 High Neck Pillar Cock','1905 Angle Cock Body',
           '1906 Sink Cock','1907 Swan Neck','1908 Sink Mixer','1909 Centre Hole Table Mounted Mixer','1910 2 Way Angle Cock',
           '1911 2 Way Bib Cock','1912 Wall Mixer','1913 3 in 1 Wall Mixer','1914 Wall Mixer with Crutch','1915 Bath Tub Plain Spout',
           '1916 Bath Tub Button Spout','1917 Non-Telephonic Wall Mixer','1918 Concealed Upper Parts'],
 'Tawy':  ['1101 Bib Cock','1103 Long Body Bib Cock','1104 Pillar Cock','1106 Angle Cock','1107 Sink Cock','1108 Swan Neck',
           '1109 Sink Mixer Wall Mounted','1110 Centre Hole Table Mounted Mixer','1111 2 Way Angle Cock','1112 2 in 1 Bib Cock',
           '1113 2 in 1 Wall Mixer','1114 3 in 1 Wall Mixer','1115 2 in 1 Wall Mixer with Crutch','1117 Bath Tub Spout',
           '1118 Bath Tub Spout with Button Attachment','1119 Wall Mixer Non-Telephonic','1121 Concealed Stop Cock & Flush'],
 'Konar': ['1401 Bib Cock','1402 Long Body Bib Cock','1403 Pillar Cock','1405 High Neck Pillar Cock','1407 Angle Cock','1408 Sink Cock',
           '1409 Swan Neck','1410 Sink Mixer Wall Mounted','1411 Centre Hole Table Mounted Mixer','1412 2 Way Angle Cock',
           '1413 2 in 1 Bib Cock','1414 2 in 1 Wall Mixer','1415 3 in 1 Wall Mixer','1416 2 in 1 Wall Mixer with Crutch',
           '1418 Bath Tub Spout','1419 Bath Spout with Button Attachment','1420 Wall Mixer Non-Telephonic',
           '1421 Exposed Parts Kit of Concealed Stop Cock & Flush','1422 Sink Cock with Flexible Swinging Spout',
           '1423 Swan Neck with Flexible Swinging Spout'],
 'Nalini':['1901 Bib Cock Body','1902 Long Body Bib Cock','1903 Pillar Cock Body','1904 Angle Cock Body','1905 2 Way Angle Cock',
           '1906 Sink Cock','1907 Sink Cock with Extended Swinging Spout','1908 Swan Neck','1909 Swan Neck with Extended Swinging Spout',
           '1910 Sink Mixer Wall Mounted','1911 Sink Mixer Wall Mounted with Extended Swinging Spout','1912 2 in 1 Wall Mixer',
           '1913 Concealed Upper Parts'],
}
ACS_PAGES = {3:'Venna',4:'Koyna',5:'Warna',6:'Penna',7:'Tawy',8:'Konar',9:'Nalini'}

# ---------------- Aexolla: section per page ----------------
AEX_PAGE = {4:('Flex','cp'),5:('Oranamix','cp'),6:('Crystal','cp'),7:('Telsa','cp'),8:('Cresta','cp'),9:('Fizz','cp'),10:('Ellen','cp'),
            11:('Edge','cp'),12:('Stick','cp'),13:('Cuma','cp'),14:('Nano','cp'),15:(None,'cp'),16:('Square Series','acc'),17:('Hexa Series','acc'),
            18:(None,'shower'),20:('One Piece Closet','san'),21:('Wall Hung Closet','san'),22:(None,'san'),23:('One Piece Basin','san'),
            24:('Wash Basin','san'),25:(None,'san'),26:('Table Top Basin','san'),27:(None,'san'),28:('Urinal','san'),
            29:('Wash Basin with Pedestal','san'),30:(None,'san'),31:('Designer One Piece Basin','san'),32:('Designer Wash Basin with Pedestal','san'),
            33:(None,'san'),34:('Designer Table Top Basin','san'),35:('Designer Table Top Basin','san')}
# cell index -> (code, name) overrides where OCR failed or the section changes mid-page
AEX_FIX = {
 81:('1913','Cresta 3 in 1 Wall Mixer'),86:('1918','Cresta Concealed Upper Parts'),
 117:('1312','Ellen 2 Way Angle Cock'),118:('1313','Ellen 2 in 1 Bib Cock'),119:('1314','Ellen 2 in 1 Wall Mixer'),
 149:('1106',None),153:('1110',None),154:('1111','Stick 2 Way Angle Cock'),155:('1112','Stick 2 in 1 Bib Cock'),156:('1113','Stick 2 in 1 Wall Mixer'),
 157:('1114',None),158:('1115','Stick 2 in 1 Wall Mixer with Crutch'),159:('1117',None),160:('1118',None),161:('1119','Stick Concealed Stop Cock & Flush'),
 162:('1121','Stick Bath Tub Spout with Button Attachment'),
 191:('103','Concealed Stop Cock Body Light 15mm'),192:('105','Flush Cock Body – Model 105'),193:('106','Flush Cock Body – Model 106'),
 194:('109','Concealed Single Lever Sink Mixer Body with Upper Parts'),195:('112','Long Concealed Stop Cock Body with Upper Parts'),196:('120','Nova Bib Cock'),
 197:('107A','High Flow Single Lever Diverter with Upper Parts (107A)'),198:('107B','High Flow Single Lever Diverter with Upper Parts (107B)'),
 199:('107C','High Flow Single Lever Diverter with Upper Parts (107C)'),200:('107D','High Flow Single Lever Diverter with Upper Parts (107D)'),
 201:('108A','Concealed Wall Mixer Body with Upper Parts (108A)'),202:('108B','Concealed Wall Mixer Body with Upper Parts (108B)'),
 203:('108C','Concealed Wall Mixer Body with Upper Parts (108C)'),204:('108D','Concealed Wall Mixer Body with Upper Parts (108D)'),
 205:('108E','Concealed Wall Mixer Body with Upper Parts (108E)'),
 206:('110','Metropole Auto-Closing Flush Valve (Square Flange)'),207:('110R','Metropole Auto-Closing Flush Valve (Round Flange)'),
 228:('201-204','Overhead Square Elegant Shower (SS)'),229:('205','Overhead Shower with Arm and Flange (3") – Model 205'),230:('206','Overhead Shower with Arm and Flange (3") – Model 206'),
 231:('207','Overhead Shower with Arm and Flange (4")'),232:('208','Overhead Shower with Arm and Flange'),233:('209','Overhead Air Shower with Arm and Flange'),
 234:('210','Shower Arm Round'),235:('211','Shower Arm Square'),
 236:('251','Health Faucet with 1 m Tube & Stand (Brass) – Model 251'),237:('252','Health Faucet with 1 m Tube & Stand (Brass) – Model 252'),
 238:('253','Health Faucet with 1 m Tube & Stand (ABS) – Model 253'),239:('254','Health Faucet with 1 m Tube & Stand (ABS) – Model 254'),
 240:('255','Shower & Health Faucet Tube'),241:('265/266','Shower & Health Faucet Hook'),
 242:('SC-251','European Toilet Seat Cover'),243:('SC-252','Anglo Indian Seat Cover'),
 254:('5111',None),266:('5211','Floor Mount Closet'),267:('5212','Floor Mount Closet'),
 268:('5301','Water Closet E.W.C. (S-Trap)'),269:('5302','Water Closet E.W.C. (P-Trap)'),270:('5303','Water Closet E.W.C. Square'),
 271:('5304','Concealed Water Closet'),272:('5305','Anglo Indian Water Closet'),
 287:('5510',None),288:('5511',None),289:('5512',None),290:('5513',None),291:('5514',None),
 292:('5515','Half One Piece Basin'),293:('5516','Half One Piece Basin'),294:('5517','Half One Piece Basin'),
 305:('5611',None),313:('5701','Indian Pan'),314:('5702','Indian Pan'),315:('5703','Indian Pan'),316:('5704','Indian Pan'),317:('5705','Indian Pan'),318:('5706','Indian Pan'),
 333:('5810',None),334:('5811',None),335:('5812','Wash Basin Half Pedestal'),336:('5813','Wash Basin Half Pedestal'),337:('5814','Wash Basin Half Pedestal'),338:('5815','Wash Basin Half Pedestal'),
 348:('111',None),349:('112',None),350:('113',None),351:('114',None),352:('115',None),353:('116',None),354:('117',None),355:('118',None),356:('119',None),
 357:('120',None),358:('121',None),359:('122',None),360:('123',None),361:('124',None),362:('125',None),
 363:('128','Designer One Piece Closet'),364:('129','Designer One Piece Closet'),365:('130','Designer One Piece Closet'),
}
SIZE_FIX = {289:'15" x 11"',290:'16" x 10"',291:'17" x 12"',292:'15" x 14"',293:'15" x 14"',333:'23" x 18" x 35"',334:'26" x 21" x 34"',
            335:'18" x 15" x 17"',336:'18" x 14" x 19"',337:'18" x 20" x 15"',338:'17" x 19" x 13"',323:'15" x 12" x 11"'}
VARIANTS = {228:['4" x 4" (201)','6" x 6" (202)','8" x 8" (203)','10" x 10" (204)'],234:['6"','9"','12"','15"'],235:['12"','15"','18"','24"'],
            240:['1 m Medium','1 m Heavy','1.5 m Medium','1.5 m Heavy'],241:['ABS (265)','Metal (266)'],
            206:['32 mm (110A)','40 mm (110B)'],207:['32 mm (110A)','40 mm (110B)']}

def main(acs_dir, aex_dir, out):
    res = []
    acs = json.load(open(acs_dir + '/cells.json'))
    by_range = {}
    for c in acs:
        rng = ACS_PAGES[c['page']]; by_range.setdefault(rng, []).append(c)
    for rng, cells in by_range.items():
        assert len(cells) == len(ACS[rng]), (rng, len(cells), len(ACS[rng]))
        for c, label in zip(cells, ACS[rng]):
            code, name = label.split(' ', 1)
            oc = ocr_name(c['text'])[0]
            res.append(dict(cell=c['id'], brand='ACS', range=rng, code=code, name=f'{rng} {name}', kind='cp', ocr_code=oc, variants=[]))
    aex = json.load(open(aex_dir + '/cells.json'))
    for i, c in enumerate(aex):
        rng, kind = AEX_PAGE[c['page']]
        SEC = {25: 'Wash Basin', 27: 'Table Top Basin', 30: 'Wash Basin with Pedestal', 33: 'Designer Wash Basin with Pedestal', 22: None}
        if rng is None and c['page'] in SEC: rng = SEC[c['page']]
        code, nm, size = ocr_name(c['text'])
        fc, fn = AEX_FIX.get(i, (None, None))
        code = fc or code
        if c['page'] == 15 and rng is None: pass
        if fn: name = fn
        elif rng and kind in ('cp', 'acc'): name = f'{rng} {nm}'
        elif rng: name = rng
        else: name = nm
        name = tidy(name)
        if kind == 'san' and code and not fn: name = rng
        if kind == 'san': name = f'{name} {code}'
        size = SIZE_FIX.get(i, size)
        var = VARIANTS.get(i, [])
        if size and not var: var = [size.replace('”', '"')]
        res.append(dict(cell=c['id'], brand='Aexolla', range=(rng if kind in ('cp', 'acc') else None), section=rng, code=code, name=name, kind=kind, variants=var, page=c['page']))
    json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
    print(len(res))

if __name__ == '__main__':
    main(*sys.argv[1:4])
