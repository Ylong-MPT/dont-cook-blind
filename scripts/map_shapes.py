"""把公开的地图轮廓简化成色块，写进 scripts/map.json。只有要改地图时才需要跑，平时 build.py 直接读 map.json。
Turns public map outlines into simple blocks (scripts/map.json). Only run this to change the map.

需要 shapely 2.1 以上，和 Natural Earth（公有领域）的两个文件：
  ne_50m_admin_0_countries.geojson、ne_10m_admin_1_states_provinces.geojson
用法：python scripts/map_shapes.py <放这两个文件的文件夹>

加了新的国家：在 COUNTRIES 里写上它包括哪些国家代码。要让某个省、大区单独亮起来：在 AREAS 里加一行。
色块分的是菜的来源，不是国界的立场。
"""
import json
import os
import sys
from collections import defaultdict
from math import log, pi, radians, tan

import shapely
from shapely.geometry import box, shape

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH = 1000  # 整个世界宽 1000 个单位


def project(lon, lat):
    lat = max(-84.0, min(84.0, lat))
    return (lon + 169) / 360 * WIDTH, WIDTH / 2 - log(tan(pi / 4 + radians(lat) / 2)) * WIDTH / 2 / pi


# 目录里的 id -> 国家代码。没写的国家就是底图
COUNTRIES = {
    'cn': 'CHN HKG MAC', 'tw': 'TWN', 'jp': 'JPN', 'kr': 'KOR', 'th': 'THA', 'vn': 'VNM', 'sea': 'MMR LAO KHM MYS SGP IDN PHL BRN TLS', 'in': 'IND',
    'me': 'TUR SYR LBN ISR PSX JOR IRQ IRN SAU YEM OMN ARE QAT BHR KWT CYP CYN', 'it': 'ITA SMR VAT', 'fr': 'FRA MCO', 'es': 'ESP', 'gr': 'GRC', 'de': 'DEU', 'uk': 'GBR',
    'ee': 'POL CZE SVK HUN ROU BGR MDA UKR BLR RUS', 'us': 'USA', 'mx': 'MEX', 'caribbean': 'CUB HTI DOM JAM PRI TTO BHS', 'pe': 'PER', 'br': 'BRA', 'ar': 'ARG',
    'ma': 'MAR SAH DZA TUN LBY', 'et': 'ETH ERI', 'wa': 'NGA GHA CIV SEN MLI BFA BEN TGO GIN SLE LBR GMB GNB NER', 'au': 'AUS NZL',
}
CONTINENTS = {'Asia': 'asia', 'Europe': 'europe', 'North America': 'north-america', 'South America': 'south-america', 'Africa': 'africa', 'Oceania': 'oceania'}

# 能单独亮起来的地方：国家代码 + 省名（或大区名）。只写国家代码就是整个国家
AREAS = {
    'sichuan': 'CHN:Sichuan|Chongqing', 'hunan': 'CHN:Hunan', 'guangdong': 'CHN:Guangdong', 'jiangsu': 'CHN:Jiangsu', 'shanghai': 'CHN:Shanghai',
    'shandong': 'CHN:Shandong', 'beijing': 'CHN:Beijing', 'shaanxi': 'CHN:Shaanxi', 'zhejiang': 'CHN:Zhejiang',
    'burgundy': 'FRA:Côte-d’Or|Nièvre|Saône-et-Loire|Yonne', 'gascony': 'FRA:Gers|Landes|Hautes-Pyrénées', 'bordeaux': 'FRA:Gironde', 'paris': 'FRA:Île-de-France', 'riviera': 'FRA:Var|Alpes-Maritimes',
    'louisiana': 'USA:Louisiana',
    'emilia-romagna': 'ITA:Emilia-Romagna', 'puglia': 'ITA:Apulia', 'extremadura': 'ESP:Extremadura', 'bavaria': 'DEU:Bavaria', 'isan': 'THA:Northeastern', 'lima': 'PER:Lima|Callao',
    'hungary': 'HUN', 'tunisia': 'TUN', 'morocco': 'MAR', 'australia': 'AUS', 'new-zealand': 'NZL',
}

# 每张图：西、东、南、北。国家自己有一张图的，用省来画
FRAMES = {
    'world': (-130, 180, -50, 70), 'asia': (74, 146, 2, 53), 'europe': (-10, 30, 35, 59), 'africa': (-18, 51, -35, 38), 'south-america': (-82, -34, -55, 13),
    'north-america': (-128, -60, 9, 55), 'oceania': (113, 179, -47, -10), 'cn': (98, 123, 20, 42), 'us': (-125, -66, 24.5, 49.5), 'fr': (-5, 9.5, 41.3, 51.2),
}
DEEP = {'cn': ('CHN', .3), 'us': ('USA', .45), 'fr': ('FRA', .09)}


def load(folder, name):
    with open(os.path.join(folder, name), encoding='utf-8') as f:
        return json.load(f)['features']


def geom(feature):
    far = feature['properties'].get('ADM0_A3') in ('RUS', 'FJI')  # 跨过 180 度的，接回右边
    g = shapely.transform(shape(feature['geometry']), lambda pts: [project(x + 360 if far and x < -160 else x, y) for x, y in pts])
    return shapely.make_valid(g)


def polygons(g):
    return [p for p in shapely.get_parts(shapely.get_parts(g) if g.geom_type == 'GeometryCollection' else g) if p.geom_type == 'Polygon']


def path(g, digits, smallest):
    out = []
    for p in polygons(g):
        if p.area < smallest:
            continue
        for ring in [p.exterior, *(r for r in p.interiors if shapely.Polygon(r).area > smallest)]:
            pts, last = [], None
            for x, y in list(ring.coords)[:-1]:
                q = f'{x:.{digits}f}'.rstrip('0').rstrip('.') + ' ' + f'{y:.{digits}f}'.rstrip('0').rstrip('.')
                if q != last:
                    pts.append(q)
                last = q
            if len(pts) > 2:
                out.append('M' + 'L'.join(pts) + 'Z')
    return ''.join(out)


def simplify(shapes, tolerance):
    """相邻的块一起简化，边界不会裂开。"""
    keys = list(shapes)
    return dict(zip(keys, shapely.coverage_simplify([shapes[k] for k in keys], tolerance)))


def main(folder):
    raw = {f['properties']['ADM0_A3']: (f['properties']['CONTINENT'], geom(f)) for f in load(folder, 'ne_50m_admin_0_countries.geojson')}
    raw.pop('ATA', None)
    owner = {code: id_ for id_, codes in COUNTRIES.items() for code in codes.split()}
    shapes, home = {}, {}
    for code, (continent, g) in raw.items():
        cont = CONTINENTS.get(continent, 'africa')
        pieces = [(cont, g)]
        if code == 'RUS':  # 乌拉尔山两边各算各的洲
            ural = [project(*p) for p in ((67, 69), (62, 66), (59.5, 62), (59, 58), (60, 54.5), (58, 51.5), (54, 50.5))]
            west = shapely.Polygon([(-99, ural[0][1] - 1), (-99, ural[0][1] - 500), (ural[0][0], ural[0][1] - 500), *ural, (ural[-1][0], 1999), (-99, 1999)])
            pieces = [('europe', g.intersection(west)), ('asia', g.difference(west))]
        if code == 'FRA':  # 海外省不跟着法国一起亮
            far = project(-20, 0)[0]
            pieces = [('europe', g.intersection(box(far, 0, 560, 480))), ('south-america', g.intersection(box(-99, 0, far, 999)))]
        for i, (c, piece) in enumerate(pieces):
            key = f'{code}-{i}'
            shapes[key], home[key] = shapely.set_precision(piece, .0005), (c, owner.get(code, '') if i == 0 else '')

    out = {'frames': {}, 'world': [], 'near': {}, 'areas': {}, 'deep': {}}
    for name, (w, e, s, n) in FRAMES.items():
        x0, y0 = project(w, n)
        x1, y1 = project(e, s)
        out['frames'][name] = [round(v, 2) for v in (x0, y0, x1 - x0, y1 - y0)]

    def layer(tolerance, digits, smallest, only=None):
        groups = defaultdict(list)
        for key, g in simplify(shapes, tolerance).items():
            if only is None or home[key][0] == only:
                groups[home[key] + (key if not home[key][1] else key[:3],)].append(g)
        rows = []
        for (cont, id_, code), gs in sorted(groups.items()):
            d = path(shapely.union_all(gs), digits, smallest)
            if d:
                rows.append([cont, id_, d])
        return rows

    out['world'] = layer(1.1, 1, 1.6)
    for cont in CONTINENTS.values():
        out['near'][cont] = layer(.3, 2, .3, cont)

    provinces = defaultdict(list)
    for f in load(folder, 'ne_10m_admin_1_states_provinces.geojson'):
        p = f['properties']
        if p['adm0_a3'] in {a.split(':')[0] for a in AREAS.values()} and f['geometry']:
            provinces[p['adm0_a3']].append((p['name_en'] or p['name'] or '', p['region'] or '', f))
    near = simplify(shapes, .3)
    split = {}  # 省 -> 单独亮的地方
    for area, where in AREAS.items():
        code, _, names = where.partition(':')
        if not names:
            out['areas'][area] = path(near[code + '-0'], 2, .3)
            continue
        names = names.split('|')
        got = [f for name, region, f in provinces[code] if name in names or region in names]
        assert got, area
        for name, region, f in provinces[code]:
            if name in names or region in names:
                split[code, name, region] = area
        if code in [c for c, _ in DEEP.values()]:  # 这些国家自己有一张图，省画在那张图里
            continue
        whole = shapely.union_all([geom(f) for f in got])
        out['areas'][area] = path(whole.simplify(.12).buffer(.12, join_style='mitre').intersection(near[code + '-0']), 2, .05)
    for id_, (code, tolerance) in DEEP.items():
        groups = defaultdict(list)
        for name, region, f in provinces[code]:
            if code == 'FRA' and region in ('Guadeloupe', 'Guyane française', 'Martinique', 'Mayotte', 'Réunion') or 'Paracel' in name:
                continue
            area = split.get((code, name, region), '')
            groups[area, area or (region if code == 'FRA' else name)].append(shapely.set_precision(geom(f), .0005))
        done = simplify({k: shapely.union_all(v) for k, v in groups.items()}, tolerance)
        out['deep'][id_] = [[area, path(g, 2, tolerance * tolerance)] for (area, _), g in sorted(done.items())]
    with open(os.path.join(HERE, 'map.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main(sys.argv[1])
