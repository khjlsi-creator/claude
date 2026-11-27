#!/usr/bin/env python3
"""한국원자력환경공단 본사 지상주차장 - 남향 10° 톱니(계단)형 전면 캐노피 A3 SVG 3매.
현황은 gen_korad2(네이버 위성사진 축척바 환산)와 동일, 지붕만 '남향' 모듈 경사로 재설계."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_korad2 as G2
from gen_korad2 import (K2, W_STALL, AISLE, E_STALL, W_N, E_N, PITCH, Y_STALL0, CROSS, ROAD_W, CX,
                        hum, poche, table)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "korad3_drawings")
os.makedirs(OUT, exist_ok=True)

# ---------------- 남향 톱니형 설계값 (m) ----------------
TH = math.radians(10)
TAN, COS = math.tan(TH), math.cos(TH)
COL_X = [5.7, 9.9]
MW, ML, MG = 1.134, 2.278, 0.02
NX = 12                                              # 동서 모듈 수
MX0 = CX - (NX * MW + (NX - 1) * MG) / 2
PX0, PX1 = CX - 7.0, CX + 7.0                        # 도리(동서) 범위 14.0 m
PUR_H, MOD_T = 0.25, 0.03
GAP = 0.1
EAVE_UNDER = 2.50
# (북단 y, 남단 y, 모듈 행수, 보 깊이)
SEGS = [(0.5, 5.2, 2, 0.40), (5.2, 9.9, 2, 0.40), (9.9, 14.6, 2, 0.40), (14.6, 19.3, 2, 0.40),
        (19.3, 26.0, 3, 0.50), (26.0, 30.7, 2, 0.40), (30.7, 35.4, 2, 0.40), (35.4, 38.5, 1, 0.30)]
NMOD = sum(s[2] for s in SEGS) * NX
KWP = NMOD * 0.590


class Seg:
    def __init__(s, i, y0, y1, rows, bh):
        s.i, s.y0, s.y1, s.rows, s.bh = i, y0, y1, rows, bh
        s.h = y1 - y0 - GAP
        s.s = s.h / COS
        s.rise = s.h * TAN
        s.zs = EAVE_UNDER + bh / COS                 # 남단 보 상면
        s.zn = s.zs + s.rise                         # 북단 보 상면
        s.m = (s.s - (rows * ML + (rows - 1) * MG)) / 2
        s.pur = [s.m + r * (ML + MG) + f * ML for r in range(rows) for f in (0.25, 0.75)]
        s.ycol = y0 + 0.25
    def btop(s, y): return s.zn - (y - s.y0) * TAN
    def bunder(s, y): return s.btop(y) - s.bh / COS
    def ztop(s): return s.zn + (PUR_H + MOD_T) / COS
    def colh(s): return s.bunder(s.ycol)


SG = [Seg(i, *a) for i, a in enumerate(SEGS)]
Z_MAX = max(s.ztop() for s in SG)


class K3(K2):
    def save(self, name, n):
        self.titleblock(n)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" '
               f'font-family="{G2.FONT}">{self.defs}<rect width="420" height="297" fill="#fff"/>' + "".join(self.e) + "</svg>")
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)


# ======================================================================
def sheet_plan():
    sh = K3("S-A01", "평  면  도", "1:200 / 1:100")
    sh.text(16, 24, "1. 주차장 현황 및 남향 캐노피 배치 평면도 (SITE & ROOF PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:200 · 네이버 위성사진(2025.09) 축척바 환산 · 북쪽 위 · 모듈 경사면은 모두 남향", 2.6, c="#555")
    k = 5.0
    ox, oy = 24, 50
    P = lambda x, y: (ox + (x + 10) * k, oy + (y + 1.0) * k)
    a, b = P(-10, -1.0)
    sh.rect(a, b, 32 * k, 41 * k, fill="#eef3e6", stroke="#999", sw=0.25)
    a, b = P(ROAD_W[0], -1.0)
    sh.rect(a, b, (ROAD_W[1] - ROAD_W[0]) * k, 41 * k, fill="#fff", stroke="#aaa", sw=0.2)
    sh.text(a + 2.4 * k, b + 20 * k, "충효천길 진입로", 2.4, "middle", rot=-90, c="#777")
    a, b = P(AISLE[0], 1.5)
    sh.rect(a, b, (AISLE[1] - AISLE[0]) * k, 37.5 * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[1], CROSS[0])
    sh.rect(a, b, (21.8 - AISLE[1]) * k, (CROSS[1] - CROSS[0]) * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[0], 38.5)
    sh.text(a + 2.1 * k, b + 3.5, "▼ 정문·입구 (남측)", 2.4, "middle", c="#555")
    for i in range(W_N):
        x, y = P(W_STALL[0], Y_STALL0 + i * PITCH)
        sh.rect(x, y, (W_STALL[1] - W_STALL[0]) * k, PITCH * k, fill="#fff", stroke="#777", sw=0.15)
    for i in range(E_N):
        x, y = P(E_STALL[0], Y_STALL0 + i * PITCH)
        sh.rect(x, y, (E_STALL[1] - E_STALL[0]) * k, PITCH * k, fill="#fff", stroke="#777", sw=0.15)
    a, b = P(10.3, 18.8)
    sh.rect(a, b, 4.4 * k, 1.8 * k, fill="#d6e4c2", stroke="#9bb07f", sw=0.2)
    a, b = P(10.3, 25.4)
    sh.rect(a, b, 6.4 * k, 13.0 * k, fill="#d6e4c2", stroke="#9bb07f", sw=0.2, extra='rx="2"')
    sh.text(a + 3.2 * k, b + 6.5 * k, "잔디섬", 2.4, "middle", c="#6b8a45")
    # 캐노피 : 세그먼트별 모듈 면
    for sg in SG:
        pa, pb = P(PX0, sg.y0)
        sh.rect(pa, pb, (PX1 - PX0) * k, sg.h * k, fill="#bcd3e6", stroke="#1f4e79", sw=0.45, extra='fill-opacity="0.66"')
        for r in range(sg.rows + 1):
            yy = sg.y0 + (sg.m + r * (ML + MG)) * COS
            if r == sg.rows:
                yy = sg.y0 + (sg.m + sg.rows * ML + (sg.rows - 1) * MG) * COS
            sh.line(pa, oy + (yy + 1.0) * k, pa + (PX1 - PX0) * k, oy + (yy + 1.0) * k, 0.1, c="#4c7ba3")
        for i in range(NX + 1):
            xx = MX0 + i * (MW + MG) - (MG / 2 if 0 < i < NX else 0)
            sh.line(ox + (xx + 10) * k, pb, ox + (xx + 10) * k, pb + sg.h * k, 0.06, c="#4c7ba3")
        for cx_ in COL_X:
            px, py = P(cx_, sg.ycol)
            sh.rect(px - 1.0, py - 1.0, 2.0, 2.0, fill="#111", sw=0.2)
        # 남향 화살표
        p1, p2 = P(CX, sg.y0 + 0.5), P(CX, sg.y0 + min(sg.h - 0.3, 3.2))
        sh.line(p1[0], p1[1], p2[0], p2[1], 0.35, extra='marker-end="url(#arr)"')
    # 절단선 A-A (y=10.1 기둥열, S3), B-B (x=5.7)
    ay = P(0, 10.15)[1]
    sh.line(P(-9, 0)[0], ay, P(21.5, 0)[0], ay, 0.45, dash="6 1.5 1 1.5")
    for xx in (P(-9, 0)[0], P(21.5, 0)[0]):
        sh.line(xx, ay, xx, ay - 7, 0.6, extra='marker-end="url(#arr)"')
    sh.text(P(-9, 0)[0] - 1.5, ay + 4, "A", 3.8, "end", "bold"); sh.text(P(21.5, 0)[0] + 1.5, ay + 4, "A", 3.8, "start", "bold")
    bx = P(5.7, 0)[0]
    sh.line(bx, P(0, -0.8)[1], bx, P(0, 39.8)[1], 0.0)
    sh.line(bx, P(0, -0.8)[1], bx + 7, P(0, -0.8)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.line(bx, P(0, 39.8)[1], bx + 7, P(0, 39.8)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.text(bx - 1.5, P(0, -0.8)[1] - 0.5, "B", 3.8, "end", "bold"); sh.text(bx - 1.5, P(0, 39.8)[1] + 4, "B", 3.8, "end", "bold")
    # 치수
    top = oy - 3
    xs = [PX0, 5.7, 9.9, PX1]
    for i, lb in enumerate(["4,900", "4,200 (통로)", "4,900"]):
        sh.dimh(P(xs[i], 0)[0], P(xs[i + 1], 0)[0], top, -6, lb, 2.3)
    sh.dimh(P(PX0, 0)[0], P(PX1, 0)[0], top, -12, "14,000 (캐노피 폭)")
    xr = P(PX1, 0)[0]
    ys = [s.y0 for s in SG] + [38.5]
    for i in range(len(ys) - 1):
        sh.dimv(P(0, ys[i])[1], P(0, ys[i + 1])[1], xr, 7, f"{int(round((ys[i+1]-ys[i])*1000)):,}", 2.0)
    sh.dimv(P(0, 0.5)[1], P(0, 38.5)[1], xr, 14, "38,000 (캐노피 길이)")
    sh.north(ox + 150, oy + 14)
    # 범례 (우측 하단)
    lx, ly = 206, 214
    sh.text(lx, ly, "범 례", 2.8, weight="bold")
    sh.rect(lx, ly + 3, 6, 3.5, fill="#bcd3e6", stroke="#1f4e79"); sh.text(lx + 8, ly + 6, "PV 모듈 (남향 10°)", 2.4)
    sh.rect(lx + 1.5, ly + 9.5, 2, 2, fill="#111"); sh.text(lx + 8, ly + 11.2, "강관 기둥 (16본)", 2.4)
    sh.rect(lx + 52, ly + 3, 6, 3.5, fill="#fff", stroke="#777"); sh.text(lx + 60, ly + 6, "주차면 (관측)", 2.4)
    sh.rect(lx + 52, ly + 9, 6, 3.5, fill="#dcdcd0", stroke="#aaa"); sh.text(lx + 60, ly + 12, "통로·포장", 2.4)

    # ---- 상세 평면 1:100 (S3+S4) ----
    sh.text(206, 24, "2. 모듈·골조 배치 상세 (구간 3·4)", 4.0, weight="bold")
    sh.text(206, 29, "SCALE 1:100", 2.6, c="#555")
    k2 = 10.0
    dx, dy = 232, 48
    Q = lambda x, y: (dx + (x - PX0) * k2, dy + (y - 9.9) * k2)
    for sg in (SG[2], SG[3]):
        qa, qb = Q(PX0, sg.y0)
        sh.rect(qa, qb, 14 * k2, sg.h * k2, sw=0.5)
        for r in range(sg.rows):
            for i in range(NX):
                px, py = Q(MX0 + i * (MW + MG), sg.y0 + (sg.m + r * (ML + MG)) * COS)
                sh.rect(px, py, MW * k2, ML * COS * k2, fill="#cfe0ee", stroke="#1f4e79", sw=0.2)
        for s_ in sg.pur:
            p = Q(PX0, sg.y0 + s_ * COS)
            sh.line(p[0], p[1], p[0] + 14 * k2, p[1], 0.3, dash="2 1", c="#444")
        for cx_ in COL_X:
            p = Q(cx_ - 0.1, sg.y0)
            sh.rect(p[0], p[1], 0.2 * k2, sg.h * k2, sw=0.3, dash="2 1", stroke="#444")
            c = Q(cx_ - 0.175, sg.ycol - 0.175)
            sh.rect(c[0], c[1], 0.35 * k2, 0.35 * k2, fill="url(#cut)", sw=0.5)
    sh.dimh(Q(PX0, 0)[0], Q(PX1, 0)[0], dy, -6, "14,000")
    sh.dimh(Q(5.7, 0)[0], Q(9.9, 0)[0], dy, -12, "4,200")
    sh.dimv(Q(0, 9.9)[1], Q(0, 14.5)[1], dx, -6, "4,600", 2.4)
    sh.dimv(Q(0, 14.6)[1], Q(0, 19.2)[1], dx, -6, "4,600", 2.4)
    sh.text(dx, Q(0, 19.2)[1] + 7, "※ 모듈 2,278×1,134 세로 설치(경사방향 2행), 동서 12열. 구간 사이 간격 100.", 2.4)
    sh.text(dx, Q(0, 19.2)[1] + 12, "※ 점선: 보(남북) · 도리(동서).", 2.4)

    # ---- 안 비교 표 ----
    sh.text(206, 150, "3. 설계 개요", 4.0, weight="bold")
    rows = [["항목", "내용"],
            ["적용 범위", "본사 지상주차장 전체 (서측 14면 + 동측 관측 7면 + 통로·교차로)"],
            ["캐노피 규모", "남북 38 m × 동서 14 m = 532 ㎡ (8개 구간 톱니형)"],
            ["PV 모듈 / 용량", f"590Wp × {NMOD}매 = 약 {KWP:.1f} kWp (연 약 {KWP*1.33:.0f} MWh 추정)"],
            ["모듈 방향", "정남향 · 경사 10° (북 높음·남 낮음), 구간마다 같은 높이 반복"],
            ["구조 형식", "통로 양단 기둥 + 남북 방향 캔틸레버 보 + 동서 도리, 기둥 16본"],
            ["높이", f"남측 처마 최저 2.50 m / 구간 최고 약 {Z_MAX:.2f} m (교차통로 구간)"],
            ["동서 맞배 안 대비", "발전량 약 +4~7% (일반 경험치) / 북측 높이 약 3.9~4.3 m / 겨울 앞뒤 구간 음영 약 3~5%"]]
    table(sh, 206, 154, [32, 170], rows, 6.2, size=2.5)
    sh.text(206, 154 + 6.2 * 8 + 5, "※ 치수는 위성사진(5 m 축척바) 환산값 ±10%. 정확한 외곽·잔디섬 주차 여부는 현장 실측 후 확정.", 2.3, c="#a00")
    sh.save("S-A01_평면도.svg", 1)


# ======================================================================
def sheet_section():
    sh = K3("S-A02", "단  면  도", "1:100 / 1:50 / 1:150")
    # ---- A-A (동서) 1:100 ----
    sh.text(16, 24, "1. A-A 단면도 (동서 방향, 구간 3 기둥열 y=10.15 · 북쪽에서 본 모습)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, gy = 24, 100
    X = lambda x: ox + (x + 1.0) * k
    Z = lambda z: gy - z * k
    sg = SG[2]
    sh.rect(X(-1), Z(0), 16.6 * k, 1.8 * k, fill="url(#soil)", stroke="none", sw=0)
    sh.line(X(-1), Z(0), X(15.6), Z(0), 0.7)
    sh.text(X(15.6), Z(0) - 1.5, "GL ±0", 2.4, "end")
    for x0 in (1.8, 10.6):
        sh.rect(X(x0), Z(1.5), 3.8 * k, 1.2 * k, fill="#ddd", stroke="#777", sw=0.25, extra='rx="2"')
        sh.circ(X(x0 + 0.75), Z(0.3), 1.5, fill="#888", sw=0.2); sh.circ(X(x0 + 3.05), Z(0.3), 1.5, fill="#888", sw=0.2)
    for cxm in COL_X:
        sh.rect(X(cxm - 0.9), Z(0.15), 1.8 * k, 1.4 * k, fill="url(#conc)", sw=0.4)
        sh.rect(X(cxm - 1.0), Z(-1.35), 2.0 * k, 0.1 * k, fill="#fff", sw=0.2)
        zc = sg.bunder(sg.ycol) + 0.02
        poche(sh, [(X(cxm - 0.175), Z(0.15)), (X(cxm + 0.175), Z(0.15)), (X(cxm + 0.175), Z(zc)), (X(cxm - 0.175), Z(zc))])
        poche(sh, [(X(cxm - 0.1), Z(zc)), (X(cxm + 0.1), Z(zc)), (X(cxm + 0.1), Z(zc + sg.bh / COS)), (X(cxm - 0.1), Z(zc + sg.bh / COS))])
    zt = sg.btop(sg.ycol)       # 보 상면(기둥열)
    # 도리(동서 연속) + 모듈 (단면: 도리 두께 얇게 / 모듈 띠)
    sh.rect(X(PX0), Z(zt + PUR_H), 14 * k, PUR_H * k, fill="#2b2b2b", sw=0.2)
    sh.rect(X(MX0), Z(zt + PUR_H + MOD_T), (NX * MW + (NX - 1) * MG) * k, MOD_T * k, fill="#1f4e79", sw=0.2)
    xs = [PX0, 5.7, 9.9, PX1]
    yt = Z(zt + PUR_H + 0.4) - 2
    for i, lb in enumerate(["4,900", "4,200", "4,900"]):
        sh.dimh(X(xs[i]), X(xs[i + 1]), yt, -4, lb, 2.2)
    sh.dimh(X(PX0), X(PX1), yt, -10, "14,000")
    sh.dimv(Z(0), Z(EAVE_UNDER), X(PX0), -6, "남측 처마 2,500", 2.2)
    sh.dimv(Z(0), Z(sg.bunder(sg.ycol)), X(5.7), -9, f"기둥 약 {hum(sg.colh())}", 2.2) if False else None
    sh.text(X(0.0), Z(0) + 6, "서측 주차 (깊이 4.0)", 2.2, c="#555"); sh.text(X(6.5), Z(0) + 6, "통로 4.2", 2.2, c="#555")
    sh.text(X(11.0), Z(0) + 6, "동측 주차 (깊이 4.0)", 2.2, c="#555")
    sh.leader(X(5.7), Z(1.8), X(1.5), Z(2.3), "C1 □-350×350×12", anchor="start")
    sh.leader(X(12.5), Z(zt + PUR_H / 2), X(10.8), Z(zt - 1.2), "P1 C-250×90×25×4.5 (동서 연속)")
    sh.leader(X(9.9), Z(-0.6), X(11.7), Z(-0.9), "F1 독립기초 1,800×1,800×1,400")
    sh.text(X(0.0), Z(zt - 2.0), "※ 동서 방향 지붕면은 수평 (경사는 남북 방향)", 2.2)

    # ---- 구간 상세 1:50 ----
    sh.text(196, 24, "2. 구간 상세 단면 (구간 3, 남북 방향 x=5.7)", 4.0, weight="bold")
    sh.text(196, 29, "SCALE 1:75", 2.6, c="#555")
    k5 = 40.0 / 3.0
    ox5, gy5 = 222, 100
    X5 = lambda y: ox5 + (y - 9.3) * k5
    Z5 = lambda z: gy5 - z * k5
    sh.line(X5(9.3), Z5(0), X5(15.3), Z5(0), 0.7)
    sh.rect(X5(9.3), Z5(0), 6.0 * k5, 1.6 * k5, fill="url(#soil)", stroke="none", sw=0)
    sh.text(X5(15.3), Z5(0) - 1.5, "GL ±0", 2.2, "end")
    yc = sg.ycol
    sh.rect(X5(yc - 0.9), Z5(0.15), 1.8 * k5, 1.4 * k5, fill="url(#conc)", sw=0.4)
    zcu = sg.bunder(yc) + 0.02
    poche(sh, [(X5(yc - 0.175), Z5(0.15)), (X5(yc + 0.175), Z5(0.15)), (X5(yc + 0.175), Z5(zcu)), (X5(yc - 0.175), Z5(zcu))])
    g = [f'<g transform="translate({X5(sg.y0):.2f},{Z5(sg.zn):.2f}) rotate(10)">',
         f'<rect x="0" y="0" width="{sg.s*k5:.2f}" height="{sg.bh*k5:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>']
    for s_ in sg.pur:
        g.append(f'<rect x="{(s_-0.045)*k5:.2f}" y="{-PUR_H*k5:.2f}" width="{0.09*k5:.2f}" height="{PUR_H*k5:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.2"/>')
    for r in range(sg.rows):
        u = sg.m + r * (ML + MG)
        g.append(f'<rect x="{u*k5:.2f}" y="{-(PUR_H+MOD_T)*k5:.2f}" width="{ML*k5:.2f}" height="{MOD_T*k5:.2f}" fill="#1f4e79" stroke="#0d2740" stroke-width="0.2"/>')
    g.append("</g>")
    sh.add("".join(g))
    # 이웃 구간(북·남) 단부 — 계단 간격 표현
    sh.dimv(Z5(0), Z5(EAVE_UNDER), X5(sg.y1 - GAP), 8, "처마 최저 2,500", 2.2)
    sh.dimv(Z5(0), Z5(sg.ztop()), X5(sg.y0), -6, f"모듈 최고 약 {hum(sg.ztop())}", 2.2)
    sh.dimv(Z5(sg.zs), Z5(sg.zn), X5(sg.y1 - GAP), 20, f"수직 상승 {hum(sg.rise)}", 2.2)
    sh.dimh(X5(sg.y0), X5(sg.y1 - GAP), Z5(sg.ztop()) - 3, -5, f"{int(round(sg.h*1000)):,}  (수평)", 2.4)
    sh.text(X5(10.8), Z5(sg.btop(10.8)) + 13, "경사 10° (정남향 ↓)", 2.6, weight="bold")
    sh.leader(X5(yc), Z5(1.4), X5(10.2), Z5(2.2), "C1 □-350×350×12")
    sh.leader(X5(11.8), Z5(sg.btop(11.8) - 0.2), X5(12.2), Z5(0.9), "B1 H-400×200×8×13 (캔틸레버)")
    sh.leader(X5(12.9), Z5(sg.btop(12.9) + 0.1), X5(13.0), Z5(sg.btop(12.9)) - 12, "P1 도리 · PV 모듈")

    # ---- B-B ----
    sh.text(16, 140, "3. B-B 단면도 (남북 방향, 서측 기둥열 x=5.7 · 동쪽에서 본 모습)", 4.0, weight="bold")
    sh.text(16, 145, "SCALE 1:150  (북 ← → 남·정문)", 2.6, c="#555")
    kb = 1000 / 150.0
    bx0, bgy = 28, 232
    BX = lambda y: bx0 + (y + 1.0) * kb
    BZ = lambda z: bgy - z * kb
    sh.rect(BX(-1), BZ(0), 40.6 * kb, 9, fill="url(#soil)", stroke="none", sw=0)
    sh.line(BX(-1), BZ(0), BX(39.6), BZ(0), 0.6)
    for s_ in SG:
        g = [f'<g transform="translate({BX(s_.y0):.2f},{BZ(s_.zn):.2f}) rotate(10)">',
             f'<rect x="0" y="0" width="{s_.s*kb:.2f}" height="{s_.bh*kb:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.2"/>',
             f'<rect x="{s_.m*kb:.2f}" y="{-(PUR_H+MOD_T)*kb:.2f}" width="{(s_.rows*ML+(s_.rows-1)*MG)*kb:.2f}" height="{MOD_T*kb:.2f}" fill="#1f4e79"/>',
             "</g>"]
        sh.add("".join(g))
        yc_ = s_.ycol
        poche(sh, [(BX(yc_ - 0.175), BZ(0.15)), (BX(yc_ + 0.175), BZ(0.15)), (BX(yc_ + 0.175), BZ(s_.bunder(yc_))), (BX(yc_ - 0.175), BZ(s_.bunder(yc_)))])
        fw = 1.8 if s_.i != 4 else 2.2
        sh.rect(BX(yc_ - fw / 2), BZ(0.15), fw * kb, 1.4 * kb, sw=0.25, dash="2 1", stroke="#555")
        sh.text(BX(s_.y0 + 0.3), BZ(s_.zn) - 4.5, f"S{s_.i+1}", 2.4, weight="bold")
    sh.rect(BX(CROSS[0]), BZ(0) - 12, (CROSS[1] - CROSS[0]) * kb, 12, fill="none", stroke="#a00", sw=0.25, dash="1.5 1")
    sh.text(BX((CROSS[0] + CROSS[1]) / 2), BZ(0) - 13.5, "교차통로", 2.2, "middle", c="#a00")
    ys = [s_.y0 for s_ in SG] + [38.5]
    yt2 = BZ(Z_MAX) - 6
    for i in range(len(ys) - 1):
        sh.dimh(BX(ys[i]), BX(ys[i + 1]), yt2, -3, f"{int(round((ys[i+1]-ys[i])*1000)):,}", 2.0)
    sh.dimh(BX(0.5), BX(38.5), yt2, -9, "38,000")
    sh.text(BX(1.0), BZ(0) + 13, "북 (장군묘 방향)", 3.0, weight="bold"); sh.text(BX(38.0), BZ(0) + 13, "남 (정문)", 3.0, "end", "bold")

    # 높이표
    rows = [["구간", "행수", "보", "상승(m)", "최고(m)"]]
    for s_ in SG:
        rows.append([f"S{s_.i+1}", str(s_.rows), f"H-{int(s_.bh*1000)}", f"{s_.rise:.2f}", f"{s_.ztop():.2f}"])
    sh.text(300, 140, "구간별 높이", 3.4, weight="bold")
    table(sh, 300, 144, [16, 16, 24, 22, 22], rows, 5.5, size=2.4)
    sh.text(300, 144 + 5.5 * 9 + 4, "처마 최저 2.50 m (주차장법 2.3 m 이상)", 2.3, c="#555")
    sh.save("S-A02_단면도.svg", 2)


# ======================================================================
def sheet_struct():
    sh = K3("S-S01", "구  조  도", "1:100 / 1:50 / 1:25")
    sh.text(16, 24, "1. 지붕 골조 평면도 (FRAMING PLAN, 구간 3·4)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, oy = 36, 46
    Q = lambda x, y: (ox + (x - PX0) * k, oy + (y - 9.9) * k)
    for sg in (SG[2], SG[3]):
        a, b = Q(PX0, sg.y0)
        sh.rect(a, b, 14 * k, sg.h * k, sw=0.25, dash="1 1", stroke="#888")
        for s_ in sg.pur:
            p = Q(PX0, sg.y0 + s_ * COS)
            sh.rect(p[0], p[1] - 0.4, 14 * k, 0.8, fill="#9aa0a6", sw=0.25)
        for cx_ in COL_X:
            p = Q(cx_ - 0.1, sg.y0)
            sh.rect(p[0] - 0.0, p[1], 0.2 * k, sg.h * k, fill="#555", sw=0.35)
            c = Q(cx_ - 0.175, sg.ycol - 0.175)
            sh.rect(c[0], c[1], 0.35 * k, 0.35 * k, fill="url(#cut)", sw=0.7)
        t0, t1 = Q(5.7, sg.ycol), Q(9.9, sg.ycol)
        sh.line(t0[0], t0[1], t1[0], t1[1], 1.4, c="#444")
        sh.text((t0[0] + t1[0]) / 2, t0[1] - 1.5, "T1", 2.4, "middle", "bold")
        if sg.i == 2:  # X 가새
            p0, p1 = Q(5.7, sg.y0 + sg.pur[0] * COS), Q(9.9, sg.y0 + sg.pur[-1] * COS)
            sh.line(p0[0], p0[1], p1[0], p1[1], 0.3, c="#a33"); sh.line(p0[0], p1[1], p1[0], p0[1], 0.3, c="#a33")
            sh.text(p1[0] + 2, (p0[1] + p1[1]) / 2, "BR1 Φ16 X가새", 2.3, c="#a33")
    sh.text(Q(5.7, 0)[0] - 3, Q(0, 9.9)[1] + 6.5, "C1", 2.8, "end", "bold")
    sh.text(Q(5.7, 0)[0] - 1.5, Q(0, 12.5)[1], "B1", 2.8, "end", "bold")
    sh.text(Q(PX0, 0)[0] + 2, Q(0, SG[2].y0 + SG[2].pur[0] * COS)[1] - 1.5, "P1", 2.8, weight="bold")
    for i, lb in enumerate(["4,900", "4,200", "4,900"]):
        xs = [PX0, 5.7, 9.9, PX1]
        sh.dimh(Q(xs[i], 0)[0], Q(xs[i + 1], 0)[0], oy, -7, lb, 2.3)
    sh.dimh(Q(PX0, 0)[0], Q(PX1, 0)[0], oy, -13, "14,000")
    sh.dimv(Q(0, 9.9)[1], Q(0, 14.5)[1], ox, -7, "4,600", 2.3)
    sh.dimv(Q(0, 14.6)[1], Q(0, 19.2)[1], ox, -7, "4,600", 2.3)

    # ---- 부재표 ----
    sh.text(206, 24, "2. 부재 리스트 (전체)", 4.0, weight="bold")
    rows = [["부호", "부재", "규격", "수량", "재질"],
            ["C1", "기둥 (S1~4,6~8)", "□-350×350×12", "14", "SS275 HDG"],
            ["C2", "기둥 (S5, 교차통로)", "□-400×400×16", "2", "SS275 HDG"],
            ["B1", "남북 캔틸레버 보", "H-400×200×8×13 L≈4,780", "12", "SS275 HDG"],
            ["B2", "보 (S5)", "H-500×200×10×16 L≈6,900", "2", "SS275 HDG"],
            ["B3", "보 (S8)", "H-300×150×6.5×9 L≈3,100", "2", "SS275 HDG"],
            ["T1", "기둥 연결보(동서)", "H-250×125×6×9 L≈4,200", "8", "SS275 HDG"],
            ["P1", "동서 도리(연속)", "C-250×90×25×4.5 L=14,400", "32열", "SGC400 도금"],
            ["BR1", "지붕 수평가새", "Φ16 라운드바+턴버클", "일식", "SS275 HDG"],
            ["BP1", "베이스 플레이트", "PL-550×550×32 (C2: 650×650)", "16", "SS275 HDG"],
            ["F1/F2", "독립기초", "1,800² ×1,400 / 2,200² ×1,600", "14/2", "fck27 / SD400"],
            ["PV", "태양광 모듈", "590Wp 2,278×1,134", str(NMOD), "—"]]
    table(sh, 206, 28, [15, 38, 62, 13, 28], rows, 5.8, size=2.35)
    sh.text(206, 104, "3. 구조 개요 및 가정 (계획 단계 추정값)", 4.0, weight="bold")
    notes = ["① 구간(S1~S8)마다 북단 기둥 2본 + 보가 남쪽으로 캔틸레버, 도리는 동서로 연속",
             "② 동서 도리: 기둥(4.2 m) 사이 스팬 + 양단 4.9 m 외팔 / 기둥 머리는 T1 연결보",
             "③ 고정 0.30 kN/㎡, 적설·풍속은 경주 기준값 확인 후 적용 (가정)",
             "④ 개방형 경사지붕: 풍상향·불균형 적설 지배 → 기초 인발·전도 검토",
             "⑤ 개략: 기둥 하단 M≈60 kN·m (C1), 126 kN·m (C2). 기초는 가정치",
             "⑥ 구간 사이 간격 100 mm + 수직 단차(약 0.8~1.2 m)는 개방. 우수는 남단 홈통",
             "⑦ 앞 구간이 뒤 구간에 겨울 음영(약 3~5%) → 단차 확대·간격 조정 시 시뮬레이션",
             "⑧ 기존 가로수·가로등·충전기 이설, 지반조사·구조계산 후 확정 (구조기술사 검토)"]
    for i, n in enumerate(notes):
        sh.text(206, 111 + i * 5, n, 2.4)

    # ---- 기초 1:50 ----
    sh.text(16, 158, "4. 기초 단면 상세 (F1)", 4.0, weight="bold")
    sh.text(16, 163, "SCALE 1:50", 2.6, c="#555")
    k5 = 20.0
    fx, fz0 = 68, 208
    fx_ = lambda y: fx + y * k5
    fz = lambda z: fz0 - z * k5
    sh.rect(fx_(-2.2), fz(0), 4.4 * k5, 1.8 * k5, fill="url(#soil)", stroke="none", sw=0)
    sh.line(fx_(-2.2), fz(0), fx_(2.2), fz(0), 0.7)
    sh.rect(fx_(-1.0), fz(-1.25), 2.0 * k5, 0.1 * k5, fill="#fff", sw=0.25)
    sh.rect(fx_(-0.9), fz(0.15), 1.8 * k5, 1.4 * k5, fill="url(#conc)", sw=0.5)
    sh.line(fx_(-0.8), fz(-1.15), fx_(0.8), fz(-1.15), 0.6, c="#a33")
    sh.line(fx_(-0.8), fz(-1.15), fx_(-0.8), fz(0.07), 0.6, c="#a33"); sh.line(fx_(0.8), fz(-1.15), fx_(0.8), fz(0.07), 0.6, c="#a33")
    for xs_ in (-0.2, 0.2):
        sh.line(fx_(xs_), fz(0.2), fx_(xs_), fz(-0.6), 0.5, dash="2 1", c="#333")
    sh.rect(fx_(-0.275), fz(0.182), 0.55 * k5, 0.032 * k5, fill="#2b2b2b", sw=0.3)
    poche(sh, [(fx_(-0.175), fz(0.182)), (fx_(0.175), fz(0.182)), (fx_(0.175), fz(1.1)), (fx_(-0.175), fz(1.1))])
    sh.line(fx_(-0.3), fz(1.13), fx_(0.3), fz(1.13), 0.3, dash="1 1")
    sh.dimv(fz(0.15), fz(-1.25), fx_(-0.9), -8, "1,400", 2.4)
    sh.text(fx_(0), fz(-1.25) + 6, "1,800 × 1,800 (평면)", 2.6, "middle")
    sh.leader(fx_(0.8), fz(-1.15), fx_(1.6), fz(-0.9), "하부철근 D22@150 양방향")
    sh.leader(fx_(0.2), fz(-0.4), fx_(1.6), fz(-0.2), "앵커볼트 M24 L=800")
    sh.leader(fx_(0.22), fz(0.19), fx_(1.4), fz(1.0), "BP1 PL-550×550×32")
    sh.leader(fx_(-0.175), fz(0.9), fx_(-1.3), fz(1.25), "C1 □-350×350×12", anchor="end")

    # ---- 보-기둥 접합 1:25 (남북 방향, 10°) ----
    sh.text(250, 158, "5. 보-기둥 접합부 (C1-B1, 남북 방향)", 4.0, weight="bold")
    sh.text(250, 163, "SCALE 1:25 (개념도)", 2.6, c="#555")
    k2 = 40.0
    cx, cy = 300, 228
    poche(sh, [(cx - 0.175 * k2, cy), (cx + 0.175 * k2, cy), (cx + 0.175 * k2, cy - 0.9 * k2), (cx - 0.175 * k2, cy - 0.9 * k2)])
    sh.rect(cx - 0.3 * k2, cy - 0.93 * k2, 0.6 * k2, 0.03 * k2, fill="#555", sw=0.3)
    g = [f'<g transform="translate({cx:.2f},{cy - 0.93*k2:.2f}) rotate(10)">',
         f'<rect x="{-0.45*k2:.2f}" y="{-0.4*k2:.2f}" width="{2.0*k2:.2f}" height="{0.4*k2:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>',
         f'<rect x="{-0.2*k2:.2f}" y="{-0.4*k2-0.25*k2:.2f}" width="{0.09*k2:.2f}" height="{0.25*k2:.2f}" fill="#2b2b2b"/>',
         f'<rect x="{0.8*k2:.2f}" y="{-0.4*k2-0.25*k2:.2f}" width="{0.09*k2:.2f}" height="{0.25*k2:.2f}" fill="#2b2b2b"/>',
         f'<rect x="{-0.2*k2:.2f}" y="{-0.4*k2-0.28*k2:.2f}" width="{1.1*k2:.2f}" height="{0.03*k2:.2f}" fill="#1f4e79"/>',
         "</g>"]
    sh.add("".join(g))
    for bxs in (-0.18, 0.18):
        sh.circ(cx + bxs * k2, cy - 0.915 * k2, 0.9, fill="#fff", sw=0.3)
    sh.text(cx - 40, cy - 1.35 * k2 - 0, "↑ 북 (높은 쪽)", 2.4)
    sh.text(cx + 75, cy - 0.45 * k2, "남 ↓ (낮은 쪽)", 2.4)
    sh.leader(cx + 0.9 * k2, cy - 0.93 * k2 + 4, cx + 70, cy - 1.3 * k2, "B1 H-400×200×8×13")
    sh.leader(cx + 0.175 * k2, cy - 0.4 * k2, cx + 28, cy - 0.3 * k2, "C1 □-350×350×12")
    sh.leader(cx + 0.3 * k2, cy - 0.93 * k2, cx + 30, cy - 0.7 * k2 + 6, "캡플레이트 PL-500×500×25")
    sh.text(cx - 52, cy + 9, "※ 보는 캡플레이트 위 고장력볼트 4-M22 체결, 10° 쐐기판", 2.3)
    sh.save("S-S01_구조도.svg", 3)


if __name__ == "__main__":
    sheet_plan(); sheet_section(); sheet_struct()
    print("done", OUT, f"{KWP:.1f} kWp NMOD={NMOD} Zmax={Z_MAX:.2f}")
    for s in SG:
        print(s.i + 1, f"h={s.h:.2f} rise={s.rise:.2f} zn={s.zn:.2f} col={s.colh():.2f} top={s.ztop():.2f}")
