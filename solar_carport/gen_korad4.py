#!/usr/bin/env python3
"""한국원자력환경공단 본사 지상주차장 - [B안] 남향 5° 4구간 캐노피, 기둥 10본 (경계 공유형) A3 SVG 3매.
현황은 gen_korad2(네이버 위성사진 축척바 환산)와 동일."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_korad2 as G2
from gen_korad2 import (K2, W_STALL, AISLE, E_STALL, W_N, E_N, PITCH, Y_STALL0, CROSS, ROAD_W, CX,
                        hum, poche, table)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "korad4_drawings")
os.makedirs(OUT, exist_ok=True)

TH = math.radians(5)
TAN, COS = math.tan(TH), math.cos(TH)
COL_X = [5.7, 9.9]
MW, ML, MG = 1.134, 2.278, 0.02
NX = 12
MX0 = CX - (NX * MW + (NX - 1) * MG) / 2
PX0, PX1 = CX - 7.0, CX + 7.0
PUR_H, MOD_T = 0.25, 0.03
BH = 0.40
EAVE_UNDER = 2.50
ROW_Y = [0.5, 10.1, 19.7, 29.3, 38.9]                # 기둥열 y (교차통로 20.8~25.2 회피)
NSEG = 4
ROWS = 4
HALFC = 0.2                                          # 보 단부 ~ 기둥 중심
Z_S = EAVE_UNDER + BH / COS                          # 남단 보 상면
KWP_ = NSEG * ROWS * NX * 0.590
NMOD = NSEG * ROWS * NX
KWP = KWP_


class Seg:
    def __init__(s, i):
        s.i = i
        s.yn, s.ys = ROW_Y[i], ROW_Y[i + 1]
        s.y0, s.y1 = s.yn + HALFC, s.ys - HALFC       # 보 수평 범위
        s.h = s.y1 - s.y0
        s.s = s.h / COS
        s.rise = s.h * TAN
        s.zs, s.zn = Z_S, Z_S + s.rise
        s.m = (s.s - (ROWS * ML + (ROWS - 1) * MG)) / 2
        s.pur = [s.m + r * (ML + MG) + f * ML for r in range(ROWS) for f in (0.25, 0.75)]
    def btop(s, y): return s.zn - (y - s.y0) * TAN
    def bunder(s, y): return s.btop(y) - BH / COS
    def ztop(s): return s.zn + (PUR_H + MOD_T) / COS


SG = [Seg(i) for i in range(NSEG)]
Z_MAX = max(s.ztop() for s in SG)
COL_TOP = [SG[0].bunder(SG[0].y0)] * 4 + [EAVE_UNDER]   # 기둥열별 기둥 상단(보 하면)


class K4(K2):
    def titleblock(self, n):
        self.rect(10, 10, 400, 277, sw=0.7); self.rect(12, 12, 396, 273, sw=0.2)
        y0 = 262
        self.rect(10, y0, 400, 25, sw=0.5)
        for xv in (130, 285, 345):
            self.line(xv, y0, xv, 287, 0.4)
        self.text(14, y0 + 6, "공사명", 2.4, c="#555")
        self.text(14, y0 + 12, "본사 지상주차장 태양광 캐노피 [B안]", 4.2, weight="bold")
        self.text(14, y0 + 17.5, "한국원자력환경공단 (경북 경주시 충효천길 19)", 2.8)
        self.text(14, y0 + 22.5, f"남향 5° · 기둥 10본 · 지붕 38.4×14 m · {KWP:.1f} kWp", 2.8)
        self.text(134, y0 + 6, "도면명", 2.4, c="#555")
        self.text(134, y0 + 17, self.title, 7.5, weight="bold")
        self.text(289, y0 + 6, "축척", 2.4, c="#555")
        self.text(289, y0 + 15, self.scale, 3.8, weight="bold")
        self.text(289, y0 + 22, "단위: m 또는 mm (표기 따름)", 2.4)
        self.text(349, y0 + 6, "도면번호", 2.4, c="#555")
        self.text(349, y0 + 17, f"{self.code} ({n}/3)", 6.0, weight="bold")
        self.text(349, y0 + 23.5, "※ 위성사진 환산(±10%) · 현장실측 후 확정", 2.1, c="#a00")

    def save(self, name, n):
        self.titleblock(n)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" '
               f'font-family="{G2.FONT}">{self.defs}<rect width="420" height="297" fill="#fff"/>' + "".join(self.e) + "</svg>")
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)


def site_base(sh, P, k):
    a, b = P(-10, -1.0)
    sh.rect(a, b, 32 * k, 41 * k, fill="#eef3e6", stroke="#999", sw=0.25)
    a, b = P(ROAD_W[0], -1.0)
    sh.rect(a, b, (ROAD_W[1] - ROAD_W[0]) * k, 41 * k, fill="#fff", stroke="#aaa", sw=0.2)
    sh.text(a + 2.4 * k, b + 20 * k, "충효천길 진입로", 2.4, "middle", rot=-90, c="#777")
    a, b = P(AISLE[0], 1.5)
    sh.rect(a, b, (AISLE[1] - AISLE[0]) * k, 37.5 * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[1], CROSS[0])
    sh.rect(a, b, (21.8 - AISLE[1]) * k, (CROSS[1] - CROSS[0]) * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[0], 38.9)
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


# ======================================================================
def sheet_plan():
    sh = K4("B-A01", "평  면  도", "1:200 / 1:100")
    sh.text(16, 24, "1. 주차장 현황 및 [B안] 남향 캐노피 배치 평면도 (SITE & ROOF PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:200 · 네이버 위성사진(2025.09) 축척바 환산 · 북쪽 위 · 모듈 경사면 정남향 5°", 2.6, c="#555")
    k = 5.0
    ox, oy = 24, 50
    P = lambda x, y: (ox + (x + 10) * k, oy + (y + 1.0) * k)
    site_base(sh, P, k)
    for sg in SG:
        pa, pb = P(PX0, sg.y0)
        sh.rect(pa, pb, 14 * k, sg.h * k, fill="#bcd3e6", stroke="#1f4e79", sw=0.45, extra='fill-opacity="0.66"')
        for r in range(ROWS + 1):
            yy = sg.y0 + (sg.m + (r * (ML + MG) if r < ROWS else ROWS * ML + (ROWS - 1) * MG)) * COS
            sh.line(pa, oy + (yy + 1.0) * k, pa + 14 * k, oy + (yy + 1.0) * k, 0.1, c="#4c7ba3")
        for i in range(NX + 1):
            xx = MX0 + i * (MW + MG) - (MG / 2 if 0 < i < NX else 0)
            sh.line(ox + (xx + 10) * k, pb, ox + (xx + 10) * k, pb + sg.h * k, 0.06, c="#4c7ba3")
        for cx_ in COL_X:
            p1, p2 = P(cx_, sg.y0), P(cx_, sg.y1)
            sh.line(p1[0], p1[1], p2[0], p2[1], 0.3, dash="2 1", c="#333")
        p1, p2 = P(CX, sg.y0 + 1.2), P(CX, sg.y0 + 3.6)
        sh.line(p1[0], p1[1], p2[0], p2[1], 0.4, extra='marker-end="url(#arr)"')
    for yr in ROW_Y:
        for cx_ in COL_X:
            px, py = P(cx_, yr)
            sh.rect(px - 1.0, py - 1.0, 2.0, 2.0, fill="#111", sw=0.2)
    # 절단선
    ay = P(0, ROW_Y[1])[1]
    sh.line(P(-9, 0)[0], ay, P(21.5, 0)[0], ay, 0.45, dash="6 1.5 1 1.5")
    for xx in (P(-9, 0)[0], P(21.5, 0)[0]):
        sh.line(xx, ay, xx, ay - 7, 0.6, extra='marker-end="url(#arr)"')
    sh.text(P(-9, 0)[0] - 1.5, ay + 4, "A", 3.8, "end", "bold"); sh.text(P(21.5, 0)[0] + 1.5, ay + 4, "A", 3.8, "start", "bold")
    bx = P(5.7, 0)[0]
    sh.line(bx, P(0, -0.8)[1], bx + 7, P(0, -0.8)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.line(bx, P(0, 40.0)[1], bx + 7, P(0, 40.0)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.text(bx - 1.5, P(0, -0.8)[1] - 0.5, "B", 3.8, "end", "bold"); sh.text(bx - 1.5, P(0, 40.0)[1] + 4, "B", 3.8, "end", "bold")
    # 치수
    top = oy - 3
    xs = [PX0, 5.7, 9.9, PX1]
    for i, lb in enumerate(["4,900", "4,200 (통로)", "4,900"]):
        sh.dimh(P(xs[i], 0)[0], P(xs[i + 1], 0)[0], top, -6, lb, 2.3)
    sh.dimh(P(PX0, 0)[0], P(PX1, 0)[0], top, -12, "14,000 (캐노피 폭)")
    xr = P(PX1, 0)[0]
    for i in range(NSEG):
        sh.dimv(P(0, ROW_Y[i])[1], P(0, ROW_Y[i + 1])[1], xr, 7, "9,600", 2.2)
    sh.dimv(P(0, ROW_Y[0])[1], P(0, ROW_Y[-1])[1], xr, 14, "38,400 (캐노피 길이)")
    sh.north(ox + 150, oy + 14)
    lx, ly = 206, 228
    sh.text(lx, ly, "범 례", 2.8, weight="bold")
    sh.rect(lx, ly + 3, 6, 3.5, fill="#bcd3e6", stroke="#1f4e79"); sh.text(lx + 8, ly + 6, "PV 모듈 (남향 5°)", 2.4)
    sh.rect(lx + 1.5, ly + 9.5, 2, 2, fill="#111"); sh.text(lx + 8, ly + 11.2, "강관 기둥 (10본)", 2.4)
    sh.rect(lx + 52, ly + 3, 6, 3.5, fill="#fff", stroke="#777"); sh.text(lx + 60, ly + 6, "주차면 (관측)", 2.4)
    sh.rect(lx + 52, ly + 9, 6, 3.5, fill="#dcdcd0", stroke="#aaa"); sh.text(lx + 60, ly + 12, "통로·포장", 2.4)
    sh.line(lx + 100, ly + 5, lx + 108, ly + 5, 0.3, dash="2 1"); sh.text(lx + 110, ly + 6, "남북 보(B1)", 2.4)

    # 상세 1:100 (구간 2)
    sh.text(206, 24, "2. 모듈·골조 배치 상세 (구간 2)", 4.0, weight="bold")
    sh.text(206, 29, "SCALE 1:100", 2.6, c="#555")
    k2 = 10.0
    dx, dy = 232, 46
    sg = SG[1]
    Q = lambda x, y: (dx + (x - PX0) * k2, dy + (y - ROW_Y[1]) * k2)
    qa, qb = Q(PX0, sg.y0)
    sh.rect(qa, qb, 14 * k2, sg.h * k2, sw=0.5)
    for r in range(ROWS):
        for i in range(NX):
            px, py = Q(MX0 + i * (MW + MG), sg.y0 + (sg.m + r * (ML + MG)) * COS)
            sh.rect(px, py, MW * k2, ML * COS * k2, fill="#cfe0ee", stroke="#1f4e79", sw=0.2)
    for s_ in sg.pur:
        p = Q(PX0, sg.y0 + s_ * COS)
        sh.line(p[0], p[1], p[0] + 14 * k2, p[1], 0.3, dash="2 1", c="#444")
    for cx_ in COL_X:
        p = Q(cx_ - 0.1, sg.y0)
        sh.rect(p[0], p[1], 0.2 * k2, sg.h * k2, sw=0.3, dash="2 1", stroke="#444")
        for yr in (ROW_Y[1], ROW_Y[2]):
            c = Q(cx_ - 0.175, yr - 0.175)
            sh.rect(c[0], c[1], 0.35 * k2, 0.35 * k2, fill="url(#cut)", sw=0.5)
    sh.dimh(Q(PX0, 0)[0], Q(PX1, 0)[0], dy, -6, "14,000")
    sh.dimh(Q(5.7, 0)[0], Q(9.9, 0)[0], dy, -12, "4,200")
    sh.dimv(Q(0, ROW_Y[1])[1], Q(0, ROW_Y[2])[1], dx, -6, "9,600 (기둥열 간격)", 2.4)
    sh.text(dx, Q(0, ROW_Y[2])[1] + 8, "※ 모듈 2,278×1,134 세로 설치 (경사방향 4행 × 동서 12열 = 48매/구간)", 2.4)
    sh.text(dx, Q(0, ROW_Y[2])[1] + 13, "※ 점선: 보 B1(남북, 9,200) · 도리 P1(동서). 기둥열 사이 간격 400.", 2.4)

    sh.text(206, 160, "3. 설계 개요", 4.0, weight="bold")
    rows = [["항목", "내용"],
            ["적용 범위", "본사 지상주차장 전체 (서측 14면 + 동측 관측 7면 + 통로·교차로)"],
            ["캐노피 규모", "남북 38.4 m × 동서 14 m = 약 538 ㎡ (4구간 톱니형, 구간 9.6 m)"],
            ["PV 모듈 / 용량", f"590Wp × {NMOD}매 = 약 {KWP:.1f} kWp (연 약 {KWP*1.3:.0f} MWh 추정)"],
            ["모듈 방향", "정남향 · 경사 5° (북 높음·남 낮음)"],
            ["구조 형식", "기둥열 5열 × 2본 = 10본 (구간 경계 기둥 공유), 남북 9.2 m 단순보 + 동서 도리"],
            ["높이", f"남측 처마 최저 2.50 m / 모듈 최고 약 {Z_MAX:.2f} m"],
            ["A안(기둥 16본) 대비", "기둥 6본(37%) 감소, 구간 단차 4개(8→4), 경사 10°→5°로 발전 약 -2~3%"]]
    table(sh, 206, 164, [32, 170], rows, 6.2, size=2.5)
    sh.text(206, 164 + 6.2 * 8 + 5, "※ 치수는 위성사진(5 m 축척바) 환산값 ±10%. 외곽·잔디섬 주차 여부는 현장 실측 후 확정.", 2.3, c="#a00")
    sh.save("B-A01_평면도.svg", 1)


# ======================================================================
def sheet_section():
    sh = K4("B-A02", "단  면  도", "1:100 / 1:75 / 1:150")
    sh.text(16, 24, "1. A-A 단면도 (동서 방향, 기둥열 2 · y=10.1)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, gy = 24, 102
    X = lambda x: ox + (x + 1.0) * k
    Z = lambda z: gy - z * k
    sg0, sg1 = SG[0], SG[1]
    sh.rect(X(-1), Z(0), 16.6 * k, 1.9 * k, fill="url(#soil)", stroke="none", sw=0)
    sh.line(X(-1), Z(0), X(15.6), Z(0), 0.7)
    sh.text(X(15.6), Z(0) - 1.5, "GL ±0", 2.4, "end")
    # 배후(북쪽) 지붕면 : 구간1 하부
    zlo = sg0.zs + 0.0
    zhi = sg0.ztop()
    sh.rect(X(MX0), Z(zhi), (NX * MW + (NX - 1) * MG) * k, (zhi - sg0.zs - PUR_H) * k, fill="#dbe7f1", stroke="#8ea8c0", sw=0.2)
    for cxm in COL_X:
        sh.rect(X(cxm - 0.1), Z(sg0.zs), 0.2 * k, BH / COS * k, fill="#b0b0b0", stroke="#555", sw=0.2)
    for x0 in (1.8, 10.6):
        sh.rect(X(x0), Z(1.5), 3.8 * k, 1.2 * k, fill="#ddd", stroke="#777", sw=0.25, extra='rx="2"')
        sh.circ(X(x0 + 0.75), Z(0.3), 1.5, fill="#888", sw=0.2); sh.circ(X(x0 + 3.05), Z(0.3), 1.5, fill="#888", sw=0.2)
    zc = COL_TOP[1]
    for cxm in COL_X:
        sh.rect(X(cxm - 1.1), Z(0.15), 2.2 * k, 1.5 * k, fill="url(#conc)", sw=0.4)
        sh.rect(X(cxm - 1.2), Z(-1.45), 2.4 * k, 0.1 * k, fill="#fff", sw=0.2)
        poche(sh, [(X(cxm - 0.2), Z(0.15)), (X(cxm + 0.2), Z(0.15)), (X(cxm + 0.2), Z(zc)), (X(cxm - 0.2), Z(zc))])
        poche(sh, [(X(cxm - 0.28), Z(zc)), (X(cxm + 0.28), Z(zc)), (X(cxm + 0.28), Z(zc + 0.03)), (X(cxm - 0.28), Z(zc + 0.03))])
    # 연결보 T1
    poche(sh, [(X(5.7 + 0.2), Z(zc - 0.1)), (X(9.9 - 0.2), Z(zc - 0.1)), (X(9.9 - 0.2), Z(zc - 0.35)), (X(5.7 + 0.2), Z(zc - 0.35))])
    xs = [PX0, 5.7, 9.9, PX1]
    yt = Z(zhi) - 3
    for i, lb in enumerate(["4,900", "4,200", "4,900"]):
        sh.dimh(X(xs[i]), X(xs[i + 1]), yt, -4, lb, 2.2)
    sh.dimh(X(PX0), X(PX1), yt, -10, "14,000")
    sh.dimv(Z(0), Z(zc), X(5.7), -8, f"기둥 약 {hum(zc)}", 2.2) if False else None
    sh.dimv(Z(0), Z(EAVE_UNDER), X(PX0), -6, "남측 처마 2,500", 2.2)
    sh.text(X(0.0), Z(0) + 6, "서측 주차 (깊이 4.0)", 2.2, c="#555"); sh.text(X(6.5), Z(0) + 6, "통로 4.2", 2.2, c="#555")
    sh.text(X(11.0), Z(0) + 6, "동측 주차 (깊이 4.0)", 2.2, c="#555")
    sh.leader(X(5.7), Z(1.8), X(1.5), Z(2.3), "C1 □-400×400×14", anchor="start")
    sh.leader(X(9.9), Z(zc - 0.2), X(11.0), Z(zc - 1.0), "T1 H-250×125×6×9 (연결보)")
    sh.leader(X(9.9), Z(-0.6), X(12.0), Z(-0.9), "F1 독립기초 2,200×2,200×1,500")
    sh.text(X(PX0 + 0.3), Z(zhi) + 7, "(배후) 북측 구간 지붕 하면", 2.2, c="#4c7ba3")
    sh.text(X(-0.5), Z(-1.9) + 5, "※ 동서 방향 지붕면은 수평(경사는 남북 방향). 절단면 앞쪽 구간은 생략.", 2.3)

    # ---- 구간 상세 1:75 ----
    sh.text(196, 24, "2. 구간 상세 단면 (구간 2, 남북 방향 x=5.7)", 4.0, weight="bold")
    sh.text(196, 29, "SCALE 1:75", 2.6, c="#555")
    k5 = 40.0 / 3.0
    ox5, gy5 = 212, 102
    sg = SG[1]
    X5 = lambda y: ox5 + (y - 9.3) * k5
    Z5 = lambda z: gy5 - z * k5
    sh.line(X5(9.3), Z5(0), X5(20.9), Z5(0), 0.7)
    sh.rect(X5(9.3), Z5(0), 11.6 * k5, 1.6 * k5, fill="url(#soil)", stroke="none", sw=0)
    for yr, top in ((ROW_Y[1], COL_TOP[1]), (ROW_Y[2], COL_TOP[2])):
        sh.rect(X5(yr - 1.1), Z5(0.15), 2.2 * k5, 1.5 * k5, fill="url(#conc)", sw=0.4)
        poche(sh, [(X5(yr - 0.2), Z5(0.15)), (X5(yr + 0.2), Z5(0.15)), (X5(yr + 0.2), Z5(top)), (X5(yr - 0.2), Z5(top))])
    # 구간 2 보 (북단 기둥 상부, 남단 기둥 측면 브래킷)
    g = [f'<g transform="translate({X5(sg.y0):.2f},{Z5(sg.zn):.2f}) rotate(5)">',
         f'<rect x="0" y="0" width="{sg.s*k5:.2f}" height="{BH*k5:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>']
    for s_ in sg.pur:
        g.append(f'<rect x="{(s_-0.045)*k5:.2f}" y="{-PUR_H*k5:.2f}" width="{0.09*k5:.2f}" height="{PUR_H*k5:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.2"/>')
    for r in range(ROWS):
        u = sg.m + r * (ML + MG)
        g.append(f'<rect x="{u*k5:.2f}" y="{-(PUR_H+MOD_T)*k5:.2f}" width="{ML*k5:.2f}" height="{MOD_T*k5:.2f}" fill="#1f4e79" stroke="#0d2740" stroke-width="0.2"/>')
    g.append("</g>")
    sh.add("".join(g))
    # 이웃 구간 단부 (북측: 구간1 남단, 남측: 구간3 북단)
    sg0, sg2 = SG[0], SG[2]
    g = [f'<g transform="translate({X5(sg0.y1 - 0.9):.2f},{Z5(sg0.zs + 0.9*TAN):.2f}) rotate(5)">',
         f'<rect x="0" y="0" width="{0.9/COS*k5:.2f}" height="{BH*k5:.2f}" fill="#555" stroke="#111" stroke-width="0.2"/></g>',
         f'<g transform="translate({X5(sg2.y0):.2f},{Z5(sg2.zn):.2f}) rotate(5)">',
         f'<rect x="0" y="0" width="{0.9/COS*k5:.2f}" height="{BH*k5:.2f}" fill="#555" stroke="#111" stroke-width="0.2"/></g>']
    sh.add("".join(g))
    sh.dimv(Z5(0), Z5(EAVE_UNDER), X5(ROW_Y[2]), 8, "남단 처마 2,500", 2.2)
    sh.dimv(Z5(0), Z5(sg.ztop()), X5(ROW_Y[1]), -9, f"모듈 최고 약 {hum(sg.ztop())}", 2.2)
    sh.dimv(Z5(sg.zs), Z5(sg.zn), X5(ROW_Y[2]), 18, f"수직 상승 {hum(sg.rise)}", 2.2)
    sh.dimh(X5(ROW_Y[1]), X5(ROW_Y[2]), Z5(sg.ztop()) - 3, -5, "9,600 (기둥열 간격)", 2.4)
    sh.text(X5(13.3), Z5(sg.btop(13.3)) + 13, "경사 5° (정남향 ↓)", 2.6, weight="bold")
    sh.leader(X5(ROW_Y[1]), Z5(1.4), X5(10.2), Z5(2.0), "C1 □-400×400×14")
    sh.leader(X5(14.8), Z5(sg.btop(14.8) - 0.2), X5(15.4), Z5(0.9), "B1 H-400×200×8×13 (단순보 9,200)")
    sh.leader(X5(ROW_Y[2]), Z5(2.7), X5(ROW_Y[2]) + 4, Z5(1.7), "하부 브래킷(구간 1 남단 보)", ) if False else None
    sh.text(X5(ROW_Y[2]) + 1, Z5(0) + 13, "기둥열 3: 북측 보 하단 안착(남단) / 남측 보 상단(북단)", 2.2) if False else None

    # ---- B-B ----
    sh.text(16, 150, "3. B-B 단면도 (남북 방향, 서측 기둥열 x=5.7 · 동쪽에서 본 모습)", 4.0, weight="bold")
    sh.text(16, 155, "SCALE 1:150  (북 ← → 남·정문)", 2.6, c="#555")
    kb = 1000 / 150.0
    bx0, bgy = 28, 238
    BX = lambda y: bx0 + (y + 1.0) * kb
    BZ = lambda z: bgy - z * kb
    sh.rect(BX(-1), BZ(0), 41.4 * kb, 9, fill="url(#soil)", stroke="none", sw=0)
    sh.line(BX(-1), BZ(0), BX(40.4), BZ(0), 0.6)
    for s_ in SG:
        g = [f'<g transform="translate({BX(s_.y0):.2f},{BZ(s_.zn):.2f}) rotate(5)">',
             f'<rect x="0" y="0" width="{s_.s*kb:.2f}" height="{BH*kb:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.2"/>',
             f'<rect x="{s_.m*kb:.2f}" y="{-(PUR_H+MOD_T)*kb:.2f}" width="{(ROWS*ML+(ROWS-1)*MG)*kb:.2f}" height="{MOD_T*kb:.2f}" fill="#1f4e79"/>',
             "</g>"]
        sh.add("".join(g))
        sh.text(BX(s_.y0 + 4.0), BZ(s_.zn) - 6.5, f"구간 {s_.i+1}", 2.4, "middle", weight="bold")
    for i, yr in enumerate(ROW_Y):
        top = COL_TOP[i]
        poche(sh, [(BX(yr - 0.2), BZ(0.15)), (BX(yr + 0.2), BZ(0.15)), (BX(yr + 0.2), BZ(top)), (BX(yr - 0.2), BZ(top))])
        fw = 2.2 if 0 < i < 4 else 1.8
        sh.rect(BX(yr - fw / 2), BZ(0.15), fw * kb, 1.5 * kb, sw=0.25, dash="2 1", stroke="#555")
        sh.text(BX(yr), BZ(0) + 17, f"R{i+1}", 2.4, "middle", "bold")
    sh.rect(BX(CROSS[0]), BZ(0) - 12, (CROSS[1] - CROSS[0]) * kb, 12, fill="none", stroke="#a00", sw=0.25, dash="1.5 1")
    sh.text(BX((CROSS[0] + CROSS[1]) / 2), BZ(0) - 13.5, "교차통로", 2.2, "middle", c="#a00")
    yt2 = BZ(Z_MAX) - 6
    for i in range(NSEG):
        sh.dimh(BX(ROW_Y[i]), BX(ROW_Y[i + 1]), yt2, -3, "9,600", 2.2)
    sh.dimh(BX(ROW_Y[0]), BX(ROW_Y[-1]), yt2, -9, "38,400")
    sh.text(BX(1.0), BZ(0) + 23, "북 (장군묘 방향)", 3.0, weight="bold"); sh.text(BX(38.5), BZ(0) + 23, "남 (정문)", 3.0, "end", "bold")

    rows = [["위치", "높이(m)"],
            ["남단 처마 보 하단", f"{EAVE_UNDER:.2f}"],
            ["남단 보 상단", f"{Z_S:.2f}"],
            ["기둥 상단 (R1~R4)", f"{COL_TOP[0]:.2f}"],
            ["북단 보 상단", f"{SG[0].zn:.2f}"],
            ["모듈 최고점", f"{Z_MAX:.2f}"],
            ["구간 수직 상승", f"{SG[0].rise:.2f}"]]
    sh.text(296, 150, "높이 일람", 3.4, weight="bold")
    table(sh, 296, 154, [58, 22], rows, 5.8, size=2.5)
    sh.text(296, 154 + 5.8 * 7 + 4, "처마 최저 2.5 m (주차장법 2.3 m 이상)", 2.3, c="#555")
    sh.save("B-A02_단면도.svg", 2)


# ======================================================================
def sheet_struct():
    sh = K4("B-S01", "구  조  도", "1:100 / 1:50")
    sh.text(16, 24, "1. 지붕 골조 평면도 (FRAMING PLAN, 구간 2)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, oy = 36, 44
    sg = SG[1]
    Q = lambda x, y: (ox + (x - PX0) * k, oy + (y - ROW_Y[1]) * k)
    a, b = Q(PX0, sg.y0)
    sh.rect(a, b, 14 * k, sg.h * k, sw=0.25, dash="1 1", stroke="#888")
    for s_ in sg.pur:
        p = Q(PX0, sg.y0 + s_ * COS)
        sh.rect(p[0], p[1] - 0.4, 14 * k, 0.8, fill="#9aa0a6", sw=0.25)
    for cx_ in COL_X:
        p = Q(cx_ - 0.1, sg.y0)
        sh.rect(p[0], p[1], 0.2 * k, sg.h * k, fill="#555", sw=0.35)
    for yr in (ROW_Y[1], ROW_Y[2]):
        t0, t1 = Q(5.7, yr), Q(9.9, yr)
        sh.line(t0[0], t0[1], t1[0], t1[1], 1.4, c="#444")
        sh.text((t0[0] + t1[0]) / 2, t0[1] - 1.8, "T1", 2.4, "middle", "bold")
        for cx_ in COL_X:
            c = Q(cx_ - 0.175, yr - 0.175)
            sh.rect(c[0], c[1], 0.35 * k, 0.35 * k, fill="url(#cut)", sw=0.7)
    p0, p1 = Q(5.7, sg.y0 + sg.pur[0] * COS), Q(9.9, sg.y0 + sg.pur[-1] * COS)
    sh.line(p0[0], p0[1], p1[0], p1[1], 0.3, c="#a33"); sh.line(p0[0], p1[1], p1[0], p0[1], 0.3, c="#a33")
    sh.text(p1[0] + 2, (p0[1] + p1[1]) / 2, "BR1 Φ16 X가새", 2.3, c="#a33")
    sh.text(Q(5.7, 0)[0] - 3, Q(0, ROW_Y[1])[1] - 1.5, "C1", 2.8, "end", "bold")
    sh.text(Q(5.7, 0)[0] - 2, Q(0, 15.0)[1], "B1", 2.8, "end", "bold")
    sh.text(Q(PX0, 0)[0] + 2, Q(0, sg.y0 + sg.pur[0] * COS)[1] - 1.5, "P1", 2.8, weight="bold")
    xs = [PX0, 5.7, 9.9, PX1]
    for i, lb in enumerate(["4,900", "4,200", "4,900"]):
        sh.dimh(Q(xs[i], 0)[0], Q(xs[i + 1], 0)[0], oy, -6, lb, 2.3)
    sh.dimh(Q(PX0, 0)[0], Q(PX1, 0)[0], oy, -12, "14,000")
    sh.dimv(Q(0, ROW_Y[1])[1], Q(0, ROW_Y[2])[1], ox, -7, "9,600", 2.3)

    sh.text(206, 24, "2. 부재 리스트 (전체)", 4.0, weight="bold")
    rows = [["부호", "부재", "규격", "수량", "재질"],
            ["C1", "기둥 (R2~R4 · 6본)", "□-400×400×14  H≈3,300", "6", "SS275 HDG"],
            ["C2", "기둥 (R1 · R5 · 4본)", "□-350×350×12  H≈3,300 / 2,500", "4", "SS275 HDG"],
            ["B1", "남북 단순보", "H-400×200×8×13  L≈9,230", "8", "SS275 HDG"],
            ["T1", "기둥 연결보(동서)", "H-250×125×6×9  L≈4,200", "5", "SS275 HDG"],
            ["P1", "동서 도리(연속)", "C-250×90×25×4.5  L=14,400", "32열", "SGC400 도금"],
            ["BR1", "지붕 수평가새", "Φ16 라운드바+턴버클", "일식", "SS275 HDG"],
            ["BP1", "베이스 플레이트", "PL-600×600×36", "10", "SS275 HDG"],
            ["AB", "앵커볼트", "M30 L=900 (4본/주)", "40", "SS275 / 8.8"],
            ["F1/F2", "독립기초", "2,200²×1,500 / 1,800²×1,400", "6/4", "fck27 / SD400"],
            ["PV", "태양광 모듈", "590Wp 2,278×1,134", str(NMOD), "—"]]
    table(sh, 206, 28, [15, 38, 62, 13, 28], rows, 5.8, size=2.35)
    sh.text(206, 98, "3. 구조 개요 및 가정 (계획 단계 추정값)", 4.0, weight="bold")
    notes = ["① 기둥열 5열(R1~R5) × 2본. 구간 경계 기둥이 앞 구간 남단(낮은 쪽)과 다음 구간 북단(높은 쪽)을 같이 받음",
             "② 남북 보 B1은 단순보(스팬 9.2 m), 동서 도리 P1은 기둥 사이 4.2 m + 양단 4.9 m 외팔",
             "③ 고정 0.30 kN/㎡, 적설·풍속은 경주 기준값 확인 후 적용 (가정)",
             "④ 개략: 기둥 축력 약 52 kN(C1), 하단 모멘트 약 70~100 kN·m (남북 횡력 포함)",
             "⑤ 남북 횡하중은 기둥 고정단(근입) + 지붕면 가새 BR1, 동서는 T1 연결보 + 도리 접합",
             "⑥ 개방형 저경사 지붕: 풍상향·불균형 적설 지배 → 기초 인발·전도 검토 (기초 가정치)",
             "⑦ 구간 사이 수직 단차 약 0.8 m 개방, 우수는 남단 홈통 처리 / 겨울 앞뒤 음영은 시뮬레이션",
             "⑧ 기존 가로수·가로등·충전기 이설, 지반조사·구조계산 후 확정 (구조기술사 검토)"]
    for i, n in enumerate(notes):
        sh.text(206, 105 + i * 5, n, 2.4)

    sh.text(16, 158, "4. 기초 단면 상세 (F1)", 4.0, weight="bold")
    sh.text(16, 163, "SCALE 1:50", 2.6, c="#555")
    k5 = 20.0
    fx, fz0 = 70, 205
    fx_ = lambda y: fx + y * k5
    fz = lambda z: fz0 - z * k5
    sh.rect(fx_(-2.4), fz(0), 4.8 * k5, 1.8 * k5, fill="url(#soil)", stroke="none", sw=0)
    sh.line(fx_(-2.4), fz(0), fx_(2.4), fz(0), 0.7)
    sh.rect(fx_(-1.2), fz(-1.35), 2.4 * k5, 0.1 * k5, fill="#fff", sw=0.25)
    sh.rect(fx_(-1.1), fz(0.15), 2.2 * k5, 1.5 * k5, fill="url(#conc)", sw=0.5)
    sh.line(fx_(-1.0), fz(-1.25), fx_(1.0), fz(-1.25), 0.6, c="#a33")
    sh.line(fx_(-1.0), fz(-1.25), fx_(-1.0), fz(0.07), 0.6, c="#a33"); sh.line(fx_(1.0), fz(-1.25), fx_(1.0), fz(0.07), 0.6, c="#a33")
    for xs_ in (-0.22, 0.22):
        sh.line(fx_(xs_), fz(0.2), fx_(xs_), fz(-0.7), 0.5, dash="2 1", c="#333")
    sh.rect(fx_(-0.3), fz(0.186), 0.6 * k5, 0.036 * k5, fill="#2b2b2b", sw=0.3)
    poche(sh, [(fx_(-0.2), fz(0.186)), (fx_(0.2), fz(0.186)), (fx_(0.2), fz(1.1)), (fx_(-0.2), fz(1.1))])
    sh.line(fx_(-0.3), fz(1.13), fx_(0.3), fz(1.13), 0.3, dash="1 1")
    sh.dimv(fz(0.15), fz(-1.35), fx_(-1.1), -8, "1,500", 2.4)
    sh.text(fx_(0), fz(-1.35) + 6, "2,200 × 2,200 (평면)", 2.6, "middle")
    sh.leader(fx_(1.0), fz(-1.25), fx_(1.8), fz(-1.0), "하부철근 D25@150 양방향")
    sh.leader(fx_(0.22), fz(-0.4), fx_(1.8), fz(-0.2), "앵커볼트 M30 L=900")
    sh.leader(fx_(0.25), fz(0.2), fx_(1.4), fz(1.0), "BP1 PL-600×600×36")
    sh.leader(fx_(-0.2), fz(0.9), fx_(-1.4), fz(1.3), "C1 □-400×400×14", anchor="end")

    # 접합부: 기둥열 (보 2본이 한 기둥에 높낮이로 접합)
    sh.text(250, 158, "5. 구간 경계 접합부 (기둥열 R2~R4)", 4.0, weight="bold")
    sh.text(250, 163, "SCALE 1:50 (개념도, 남북 방향)", 2.6, c="#555")
    k2 = 20.0
    cx, cy = 318, 228
    colh = 1.9
    poche(sh, [(cx - 0.2 * k2, cy), (cx + 0.2 * k2, cy), (cx + 0.2 * k2, cy - colh * k2), (cx - 0.2 * k2, cy - colh * k2)])
    sh.rect(cx - 0.3 * k2, cy - (colh + 0.03) * k2, 0.6 * k2, 0.03 * k2, fill="#555", sw=0.3)
    # 구간 k+1 (남쪽, 오른쪽): 북단이 기둥 상부에 안착, 5° 하향
    g = [f'<g transform="translate({cx + 0.2*k2:.2f},{cy - (colh+0.03)*k2:.2f}) rotate(5)">',
         f'<rect x="0" y="{-0.4*k2:.2f}" width="{2.2*k2:.2f}" height="{0.4*k2:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>',
         f'<rect x="{0.4*k2:.2f}" y="{-0.4*k2-0.25*k2:.2f}" width="{0.09*k2:.2f}" height="{0.25*k2:.2f}" fill="#2b2b2b"/>',
         f'<rect x="{1.4*k2:.2f}" y="{-0.4*k2-0.25*k2:.2f}" width="{0.09*k2:.2f}" height="{0.25*k2:.2f}" fill="#2b2b2b"/>',
         f'<rect x="{0.3*k2:.2f}" y="{-0.4*k2-0.28*k2:.2f}" width="{1.9*k2:.2f}" height="{0.03*k2:.2f}" fill="#1f4e79"/>',
         "</g>"]
    sh.add("".join(g))
    # 구간 k (북쪽, 왼쪽): 남단이 기둥 측면 브래킷에 낮게 접합
    zb = 0.75  # 브래킷 높이(기둥 하부쪽)
    yb = cy - zb * k2
    g = [f'<g transform="translate({cx - 0.2*k2 - 2.0*k2:.2f},{yb - 0.4*k2 - 2.0*k2*TAN:.2f}) rotate(5)">',
         f'<rect x="0" y="0" width="{2.0*k2/COS:.2f}" height="{0.4*k2:.2f}" fill="#555" stroke="#111" stroke-width="0.3"/>',
         "</g>"]
    sh.add("".join(g))
    sh.rect(cx - 0.2 * k2 - 0.05 * k2, yb, 0.05 * k2, 0.3 * k2, fill="#2b2b2b", sw=0.3)
    sh.text(cx - 2.2 * k2, cy - 0.3 * k2, "← 북 (구간 k)", 2.4)
    sh.text(cx + 1.0 * k2, cy - 0.6 * k2, "남 → (구간 k+1)", 2.4)
    sh.leader(cx + 1.5 * k2, cy - (colh + 0.2) * k2 + 4, cx + 20, cy - 2.7 * k2, "B1 (구간 k+1, 북단: 기둥 상부 안착)")
    sh.leader(cx - 1.3 * k2, cy - (zb + 0.4) * k2 + 6, cx - 30, cy - 2.4 * k2, "B1 (구간 k, 남단: 측면 브래킷)", anchor="end")
    sh.leader(cx + 0.2 * k2, cy - 0.4 * k2, cx + 40, cy - 0.3 * k2, "C1 □-400×400×14")
    sh.text(cx - 75, cy + 9, "※ 한 기둥에 보 2본이 상·하로 접합 → 구간 사이 수직 단차 약 0.8 m 개방 (캡플레이트+브래킷 볼트접합)", 2.2)
    sh.save("B-S01_구조도.svg", 3)


if __name__ == "__main__":
    sheet_plan(); sheet_section(); sheet_struct()
    print("done", OUT, f"{KWP:.1f} kWp NMOD={NMOD} Zmax={Z_MAX:.2f}")
    for s in SG:
        print(s.i + 1, f"h={s.h:.2f} s={s.s:.2f} rise={s.rise:.2f} zs={s.zs:.2f} zn={s.zn:.2f} m={s.m:.3f} top={s.ztop():.2f}")
    print("col tops", [f"{c:.2f}" for c in COL_TOP])
