#!/usr/bin/env python3
"""한국원자력환경공단 본사 지상 주차장 - 전면 덮개형 태양광 캐노피 (네이버 위성사진 실측 기반) A3 SVG 3매.
실측 근거: 네이버지도 위성사진 축척바(5 m = 119 px, 1179 px 폭 스크린샷)로 환산. 오차 약 ±10%."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_drawings import Sheet, table, poche, FONT

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "korad2_drawings")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------ 현황(위성사진 환산, m) : x 동, y 남(북→남)
W_STALL = (1.7, 5.7)          # 서측 주차열 x범위 (깊이 4.0)
AISLE = (5.7, 9.9)            # 남북 통로 4.2 m
E_STALL = (10.5, 14.5)        # 동측 주차열
W_N = 14                      # 서측 주차면 수 (관측)
E_N = 7                       # 동측 주차면 수 (관측, 상부)
PITCH = 2.3                   # 주차면 폭
Y_STALL0 = 2.5
CROSS = (20.8, 25.2)          # 동서 교차통로(포장 광장)
ROAD_W = (-9.9, -5.1)         # 서측 도로(충효천길 진입로)

# ------------------------------------------------ 캐노피 설계값
CX = 7.8                      # 용마루(통로 중심) x
HALF = 7.0                    # 용마루→처마 수평 7.0 m
Y0, Y1 = 0.5, 38.5            # 남북 지붕 범위 (38.0 m)
FR_Y = [1.0, 7.8, 14.6, 20.0, 26.0, 32.0, 38.0]   # 골조 열 y (교차통로 20.8~25.2 회피)
COL_X = [5.7, 9.9]            # 기둥 x (통로 양단, 주차구획선 위)
TH = math.radians(5)
TAN, COS = math.tan(TH), math.cos(TH)
BEAM_H, PUR_H, MOD_T = 0.45, 0.15, 0.03
EAVE_UNDER = 2.50
EAVE_TOP = EAVE_UNDER + BEAM_H / COS
Z_RIDGE = EAVE_TOP + HALF * TAN                     # 용마루 보 상면
MW, ML, MG = 1.134, 2.278, 0.02
NY = 32                                             # 남북 모듈 수
NS = 3                                              # 경사방향 행 수 (편측)
KWP = NY * NS * 2 * 0.590
ROOF_L, ROOF_W = Y1 - Y0, 2 * HALF


def btop(x): return Z_RIDGE - abs(x - CX) * TAN
def bunder(x): return btop(x) - BEAM_H / COS


SLOPE = HALF / COS
S0 = (SLOPE - (NS * ML + (NS - 1) * MG)) / 2
MY0 = Y0 + (ROOF_L - (NY * MW + (NY - 1) * MG)) / 2
PURLIN_S = [S0 + r * (ML + MG) + f * ML for r in range(NS) for f in (0.25, 0.75)]
Z_MAX = Z_RIDGE + (PUR_H + MOD_T) / COS + 0.0


class K2(Sheet):
    def titleblock(self, n):
        self.rect(10, 10, 400, 277, sw=0.7); self.rect(12, 12, 396, 273, sw=0.2)
        y0 = 262
        self.rect(10, y0, 400, 25, sw=0.5)
        for xv in (130, 285, 345):
            self.line(xv, y0, xv, 287, 0.4)
        self.text(14, y0 + 6, "공사명", 2.4, c="#555")
        self.text(14, y0 + 12, "본사 지상주차장 태양광 캐노피 (전면 덮개형)", 4.0, weight="bold")
        self.text(14, y0 + 17.5, "한국원자력환경공단 (경북 경주시 충효천길 19)", 2.8)
        self.text(14, y0 + 22.5, f"지붕 {ROOF_L:.0f}×{ROOF_W:.0f} m ≈ {ROOF_L*ROOF_W:.0f}㎡ · {KWP:.1f} kWp", 2.8)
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
               f'font-family="{FONT}">{self.defs}<rect width="420" height="297" fill="#fff"/>' + "".join(self.e) + "</svg>")
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)


def hum(v): return f"{round(v * 1000 / 10) * 10:,}"


# ======================================================================
def sheet_plan():
    sh = K2("N-A01", "평  면  도", "1:200 / 1:100")
    sh.text(16, 24, "1. 주차장 현황 및 캐노피 배치 평면도 (SITE & ROOF PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:200 · 네이버 위성사진(2025.09) 축척바 환산 · 북쪽 위", 2.6, c="#555")
    k = 5.0
    ox, oy = 24, 50
    P = lambda x, y: (ox + (x + 10) * k, oy + (y + 1.0) * k)

    # 배경: 부지(녹지)
    a, b = P(-10, -1.0)
    sh.rect(a, b, 32 * k, 41 * k, fill="#eef3e6", stroke="#999", sw=0.25)
    # 서측 도로
    a, b = P(ROAD_W[0], -1.0)
    sh.rect(a, b, (ROAD_W[1] - ROAD_W[0]) * k, 41 * k, fill="#fff", stroke="#aaa", sw=0.2)
    sh.text(a + 2.4 * k, b + 20 * k, "충효천길 진입로", 2.4, "middle", rot=-90, c="#777")
    # 통로(포장)
    a, b = P(AISLE[0], 1.5)
    sh.rect(a, b, (AISLE[1] - AISLE[0]) * k, 37.5 * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[1], CROSS[0])
    sh.rect(a, b, (21.8 - AISLE[1]) * k, (CROSS[1] - CROSS[0]) * k, fill="#dcdcd0", stroke="#aaa", sw=0.2)
    a, b = P(AISLE[0], 38.5)
    sh.text(a + 2.1 * k, b + 3.5, "▼ 정문·입구 (남측)", 2.4, "middle", c="#555")
    # 서측 주차면
    for i in range(W_N):
        x, y = P(W_STALL[0], Y_STALL0 + i * PITCH)
        sh.rect(x, y, (W_STALL[1] - W_STALL[0]) * k, PITCH * k, fill="#fff", stroke="#777", sw=0.15)
    # 동측 주차면 (관측 구간)
    for i in range(E_N):
        x, y = P(E_STALL[0], Y_STALL0 + i * PITCH)
        sh.rect(x, y, (E_STALL[1] - E_STALL[0]) * k, PITCH * k, fill="#fff", stroke="#777", sw=0.15)
    # 잔디섬
    a, b = P(10.3, 18.8)
    sh.rect(a, b, 4.4 * k, 1.8 * k, fill="#d6e4c2", stroke="#9bb07f", sw=0.2)
    a, b = P(10.3, 25.4)
    sh.rect(a, b, 6.4 * k, 13.0 * k, fill="#d6e4c2", stroke="#9bb07f", sw=0.2, extra='rx="2"')
    sh.text(a + 3.2 * k, b + 6.5 * k, "잔디섬", 2.4, "middle", c="#6b8a45")
    sh.text(a + 3.2 * k, b + 6.5 * k + 3.5, "(주차 여부 확인)", 2.0, "middle", c="#6b8a45")
    # 캐노피
    a, b = P(CX - HALF, Y0)
    sh.rect(a, b, ROOF_W * k, ROOF_L * k, fill="#bcd3e6", stroke="#1f4e79", sw=0.5, extra='fill-opacity="0.62"')
    for i in range(NY + 1):
        yy = MY0 + i * (MW + MG)
        sh.line(a, oy + (yy + 1.0) * k, a + ROOF_W * k, oy + (yy + 1.0) * k, 0.06, c="#4c7ba3")
    for side in (-1, 1):
        for r in range(NS + 1):
            s = S0 + r * (ML + MG)
            xx = CX + side * s * COS
            sh.line(P(xx, 0)[0], b, P(xx, 0)[0], b + ROOF_L * k, 0.1, c="#4c7ba3")
    sh.line(P(CX, 0)[0], b - 2, P(CX, 0)[0], b + ROOF_L * k + 2, 0.35, dash="3 1.5 0.6 1.5", c="#a00")
    sh.text(P(CX, 0)[0] + 1.2, b - 3, "용마루", 2.2, c="#a00")
    # 기둥
    for fy in FR_Y:
        for cx_ in COL_X:
            px, py = P(cx_, fy)
            sh.rect(px - 1.0, py - 1.0, 2.0, 2.0, fill="#111", sw=0.2)
    # 경사방향 화살표 (동서 하향)
    for yy in (6, 17, 30):
        p1, p2 = P(CX - 1.0, yy), P(CX - 5.5, yy)
        sh.line(p1[0], p1[1], p2[0], p2[1], 0.4, extra='marker-end="url(#arr)"')
        p1, p2 = P(CX + 1.0, yy), P(CX + 5.5, yy)
        sh.line(p1[0], p1[1], p2[0], p2[1], 0.4, extra='marker-end="url(#arr)"')
    sh.text(P(CX, 7.6)[0], P(CX, 7.6)[1] - 4.5, "5° 하향", 2.2, "middle")
    # 절단선 A-A (y=14.6 프레임), B-B (x=5.7 서측 기둥열)
    ay = P(0, 14.6)[1]
    sh.line(P(-9, 0)[0], ay, P(21.5, 0)[0], ay, 0.45, dash="6 1.5 1 1.5")
    for xx in (P(-9, 0)[0], P(21.5, 0)[0]):
        sh.line(xx, ay, xx, ay - 7, 0.6, extra='marker-end="url(#arr)"')
    sh.text(P(-9, 0)[0] - 1.5, ay + 4, "A", 3.8, "end", "bold"); sh.text(P(21.5, 0)[0] + 1.5, ay + 4, "A", 3.8, "start", "bold")
    bx = P(5.7, 0)[0]
    sh.line(bx, P(0, -1.0)[1], bx, P(0, 39.8)[1], 0.0)
    sh.line(bx, P(0, -1.0)[1], bx + 7, P(0, -1.0)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.line(bx, P(0, 39.8)[1], bx + 7, P(0, 39.8)[1], 0.6, extra='marker-end="url(#arr)"')
    sh.text(bx - 1.5, P(0, -1.0)[1] - 0.5, "B", 3.8, "end", "bold"); sh.text(bx - 1.5, P(0, 39.8)[1] + 4, "B", 3.8, "end", "bold")
    # 치수: 상부 (E-W)
    top = oy - 3
    xs = [CX - HALF, W_STALL[1], AISLE[1], CX + HALF]
    labels = ["4,900", "4,200 (통로)", "4,900"]
    for i in range(3):
        sh.dimh(P(xs[i], 0)[0], P(xs[i + 1], 0)[0], top, -6, labels[i], 2.3)
    sh.dimh(P(CX - HALF, 0)[0], P(CX + HALF, 0)[0], top, -12, "14,000 (캐노피 폭)")
    # 치수: 우측 (N-S 골조 간격)
    xr = P(CX + HALF, 0)[0]
    ys = [Y0] + FR_Y + [Y1]
    for i in range(len(ys) - 1):
        sh.dimv(P(0, ys[i])[1], P(0, ys[i + 1])[1], xr, 7, f"{int(round((ys[i+1]-ys[i])*1000)):,}", 2.0)
    sh.dimv(P(0, Y0)[1], P(0, Y1)[1], xr, 14, "38,000 (캐노피 길이)")
    sh.north(ox + 150, oy + 14)
    # 범례
    lx, ly = 206, 206
    sh.text(lx, ly, "범 례", 2.8, weight="bold")
    sh.rect(lx, ly + 3, 6, 3.5, fill="#bcd3e6", stroke="#1f4e79"); sh.text(lx + 8, ly + 6, "PV 모듈 캐노피", 2.4)
    sh.rect(lx + 1.5, ly + 9.5, 2, 2, fill="#111"); sh.text(lx + 8, ly + 11.2, "강관 기둥 (14본)", 2.4)
    sh.rect(lx, ly + 14, 6, 3.5, fill="#fff", stroke="#777"); sh.text(lx + 8, ly + 17, "주차면 (관측)", 2.4)
    sh.rect(lx, ly + 20, 6, 3.5, fill="#dcdcd0", stroke="#aaa"); sh.text(lx + 8, ly + 23, "통로·포장", 2.4)
    sh.rect(lx, ly + 26, 6, 3.5, fill="#d6e4c2", stroke="#9bb07f"); sh.text(lx + 8, ly + 29, "잔디섬", 2.4)

    # ---- 상세 평면 1:100 (1 bay) ----
    sh.text(206, 24, "2. 모듈·골조 배치 상세 (골조 2열 사이 1 bay)", 4.0, weight="bold")
    sh.text(206, 29, "SCALE 1:100", 2.6, c="#555")
    k2 = 10.0
    dx, dy = 232, 52
    Q = lambda x, y: (dx + (x - (CX - HALF)) * k2, dy + (y - 7.8) * k2)
    qa, qb = Q(CX - HALF, 7.8)
    sh.rect(qa, qb, ROOF_W * k2, 6.8 * k2, sw=0.5)
    for i in range(NY):
        yy = MY0 + i * (MW + MG)
        if yy >= 7.8 and yy + MW <= 14.6:
            for side in (-1, 1):
                for r in range(NS):
                    s = S0 + r * (ML + MG)
                    x0 = CX + side * s * COS if side > 0 else CX - (s + ML) * COS
                    px, py = Q(x0, yy)
                    sh.rect(px, py, ML * COS * k2, MW * k2, fill="#cfe0ee", stroke="#1f4e79", sw=0.2)
    for side in (-1, 1):
        for s in PURLIN_S:
            xx = CX + side * s * COS
            p = Q(xx, 7.8)
            sh.line(p[0], p[1], p[0], p[1] + 6.8 * k2, 0.25, dash="2 1", c="#444")
    pr = Q(CX, 7.8)
    sh.line(pr[0], pr[1] - 2, pr[0], pr[1] + 6.8 * k2 + 2, 0.35, dash="3 1.5 0.6 1.5", c="#a00")
    for fy in (7.8, 14.6):
        for cx_ in COL_X:
            p = Q(cx_ - 0.15, fy - 0.15)
            sh.rect(p[0], p[1], 0.3 * k2, 0.3 * k2, fill="url(#cut)", sw=0.5)
        p = Q(CX - HALF, fy - 0.1)
        sh.rect(p[0], p[1], ROOF_W * k2, 0.2 * k2, sw=0.3, dash="2 1", stroke="#444")
    sh.dimh(Q(CX - HALF, 0)[0], Q(CX + HALF, 0)[0], dy, -6, "14,000")
    sh.dimh(Q(5.7, 0)[0], Q(9.9, 0)[0], dy, -12, "4,200")
    sh.dimv(dy, dy + 6.8 * k2, dx, -6, "6,800")
    sh.text(dx, dy + 6.8 * k2 + 8, "※ 모듈 2,278×1,134 · 경사방향 3행 × 편측, 남북 32열 (총 192매)", 2.4)
    sh.text(dx, dy + 6.8 * k2 + 13, "※ 점선: 보(B1, 동서) · 도리(P1, 남북). 적색: 용마루", 2.4)

    # ---- 설계 개요 표 ----
    sh.text(206, 134, "3. 설계 개요", 4.0, weight="bold")
    rows = [["항목", "내용"],
            ["적용 범위", "본사 지상주차장 전체 덮개 (서측 14면 + 동측 관측 7면 + 통로·교차로)"],
            ["캐노피 규모", f"남북 {ROOF_L:.0f} m × 동서 {ROOF_W:.0f} m = {ROOF_L*ROOF_W:.0f} ㎡"],
            ["PV 모듈 / 용량", f"590Wp × {NY*NS*2}매 = 약 {KWP:.1f} kWp (연 약 {KWP*1.3:.0f} MWh 추정)"],
            ["지붕 형상", "용마루가 남북으로 지나는 맞배(양방향) 5° 완경사 — 동·서 하향"],
            ["구조 형식", "통로 양단 기둥 2열 + 양측 캔틸레버 보, 골조 7열(14본), 간격 5.4~6.8 m"],
            ["높이", f"처마 최저 {EAVE_UNDER:.2f} m / 용마루 모듈 최고 약 {Z_MAX:.2f} m (낮은 외형)"],
            ["기둥 배치", "교차통로(y=20.8~25.2)를 피해 배치, 통로 양단(x=5.7, 9.9)"]]
    table(sh, 206, 138, [32, 170], rows, 6.2, size=2.5)
    sh.text(206, 138 + 6.2 * 8 + 5, "※ 치수는 위성사진(5 m 축척바) 환산값 ±10%. 동측 하부 잔디섬 주차 여부·정확한 외곽은 현장 실측 후 확정.", 2.3, c="#a00")
    sh.save("N-A01_평면도.svg", 1)


# ======================================================================
def sheet_section():
    sh = K2("N-A02", "단  면  도", "1:50 / 1:200")
    sh.text(16, 24, "1. A-A 단면도 (동서 방향, 골조 y=14.6 · 북쪽에서 본 모습)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:50", 2.6, c="#555")
    k = 20.0
    ox, gy = 20, 124
    X = lambda x: ox + (x + 1.0) * k
    Z = lambda z: gy - z * k
    sh.rect(X(-1), Z(0), 16.6 * k, 1.9 * k, fill="url(#soil)", stroke="none", sw=0)
    sh.line(X(-1), Z(0), X(15.6), Z(0), 0.7)
    sh.text(X(15.6), Z(0) - 1.5, "GL ±0", 2.4, "end")
    # 통로 표기, 차량
    for x0 in (1.8, 10.6):
        sh.rect(X(x0), Z(1.5), 3.8 * k, 1.2 * k, fill="#ddd", stroke="#777", sw=0.25, extra='rx="3"')
        sh.circ(X(x0 + 0.75), Z(0.3), 3.0, fill="#888", sw=0.2); sh.circ(X(x0 + 3.05), Z(0.3), 3.0, fill="#888", sw=0.2)
    for xx in (W_STALL[0], W_STALL[1], E_STALL[0], E_STALL[1]):
        sh.line(X(xx), Z(0), X(xx), Z(0) + 1.8, 0.3)
    sh.text(X(3.7), Z(0) + 6, "서측 주차 (깊이 4.0)", 2.3, "middle", c="#555")
    sh.text(X(7.8), Z(0) + 6, "통로 4.2", 2.3, "middle", c="#555")
    sh.text(X(12.5), Z(0) + 6, "동측 주차 (깊이 4.0)", 2.3, "middle", c="#555")
    # 기초 + 기둥
    for cxm in COL_X:
        sh.rect(X(cxm - 0.9), Z(0.15), 1.8 * k, 1.4 * k, fill="url(#conc)", sw=0.5)
        sh.rect(X(cxm - 1.0), Z(-1.35), 2.0 * k, 0.1 * k, fill="#fff", sw=0.25)
        zc = bunder(cxm) + 0.03
        poche(sh, [(X(cxm - 0.15), Z(0.15)), (X(cxm + 0.15), Z(0.15)), (X(cxm + 0.15), Z(zc)), (X(cxm - 0.15), Z(zc))])
    # 보 + 도리 + 모듈 (양측 회전 그룹)
    ridge = (X(CX), Z(Z_RIDGE))
    Lb = HALF / COS
    g = []
    for side in (1, -1):  # +1: 동측(우로 하향), -1: 서측
        rot = 5 if side == 1 else -5
        tr = f"translate({ridge[0]:.2f},{ridge[1]:.2f}) scale({side},1) rotate(5)"
        g.append(f'<g transform="{tr}">')
        g.append(f'<rect x="0" y="0" width="{Lb*k:.2f}" height="{BEAM_H*k:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.25"/>')
        for s in PURLIN_S:
            g.append(f'<rect x="{(s-0.03)*k:.2f}" y="{-PUR_H*k:.2f}" width="{0.065*k:.2f}" height="{PUR_H*k:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.15"/>')
        for r in range(NS):
            u = S0 + r * (ML + MG)
            g.append(f'<rect x="{u*k:.2f}" y="{-(PUR_H+MOD_T)*k:.2f}" width="{ML*k:.2f}" height="{MOD_T*k:.2f}" fill="#1f4e79" stroke="#0d2740" stroke-width="0.15"/>')
        g.append("</g>")
    sh.add("".join(g))
    # 치수
    sh.dimv(Z(0), Z(EAVE_UNDER), X(CX + HALF), 8, "처마 최저 2,500")
    sh.dimv(Z(0), Z(EAVE_UNDER), X(CX - HALF), -8, "처마 최저 2,500")
    sh.dimv(Z(0), Z(Z_MAX), X(CX), -2, "") if False else None
    sh.dimv(Z(0), Z(Z_MAX), X(CX - HALF) - 14, 0, f"최고 약 {hum(Z_MAX)}") if False else None
    yt = Z(Z_MAX) - 4
    xs = [CX - HALF, 5.7, 9.9, CX + HALF]
    labs = ["4,900", "4,200", "4,900"]
    for i in range(3):
        sh.dimh(X(xs[i]), X(xs[i + 1]), yt, -5, labs[i], 2.3)
    sh.dimh(X(CX - HALF), X(CX + HALF), yt, -12, "14,000")
    sh.dimv(Z(0), Z(Z_MAX), X(CX), 0, "") if False else None
    # 높이 지시 (우측)
    sh.dimv(Z(0), Z(Z_MAX), X(CX + HALF), 20, f"최고 약 {hum(Z_MAX)}")
    sh.leader(X(5.7), Z(1.4), X(2.0), Z(2.2), "C1 □-300×300×12 H≈2,930", anchor="start")
    sh.leader(X(12.0), Z(btop(12.0) - 0.2), X(14.9), Z(3.0), "B1 H-450×200×9×14")
    sh.leader(X(12.4), Z(btop(12.4) + 0.08), X(14.9), Z(3.5), "P1 C-200×75×20×3.2")
    sh.leader(X(9.9), Z(-0.6), X(12.3), Z(-0.9), "F1 독립기초 1,800×1,800×1,400")
    sh.text(X(CX), Z(2.0), "경사 5° (동·서 하향)", 2.6, "middle")
    sh.dimh(X(5.7 - 0.9), X(5.7 + 0.9), Z(-1.35), 6, "1,800", 2.3)

    # ---- B-B ----
    sh.text(16, 172, "2. B-B 단면도 (남북 방향, 서측 기둥열 x=5.7 · 동쪽에서 본 모습)", 4.0, weight="bold")
    sh.text(16, 177, "SCALE 1:200", 2.6, c="#555")
    kb = 5.0
    bx0, bgy = 30, 243
    BX = lambda y: bx0 + (y + 1.0) * kb
    BZ = lambda z: bgy - z * kb
    sh.rect(BX(-1), BZ(0), 41.6 * kb, 10, fill="url(#soil)", stroke="none", sw=0)
    sh.line(BX(-1), BZ(0), BX(40.6), BZ(0), 0.6)
    zb0, zb1 = bunder(5.7), btop(5.7) + (PUR_H + MOD_T) / COS
    sh.rect(BX(Y0), BZ(zb1), ROOF_L * kb, (zb1 - zb0) * kb, fill="#cfe0ee", stroke="#1f4e79", sw=0.35)
    for i in range(NY + 1):
        yy = MY0 + i * (MW + MG)
        sh.line(BX(yy), BZ(zb1), BX(yy), BZ(zb0), 0.07, c="#4c7ba3")
    for i, fy in enumerate(FR_Y):
        sh.rect(BX(fy - 0.9), BZ(0.15), 1.8 * kb, 1.4 * kb, sw=0.25, dash="2 1", stroke="#555")
        poche(sh, [(BX(fy - 0.15), BZ(0.15)), (BX(fy + 0.15), BZ(0.15)), (BX(fy + 0.15), BZ(bunder(5.7))), (BX(fy - 0.15), BZ(bunder(5.7)))])
        poche(sh, [(BX(fy - 0.1), BZ(bunder(5.7))), (BX(fy + 0.1), BZ(bunder(5.7))), (BX(fy + 0.1), BZ(btop(5.7))), (BX(fy - 0.1), BZ(btop(5.7)))])
        sh.text(BX(fy), BZ(zb1) - 1.5, f"F{i+1}", 2.4, "middle", "bold")
    ys = [Y0] + FR_Y + [Y1]
    yt2 = BZ(zb1) - 6
    for i in range(len(ys) - 1):
        sh.dimh(BX(ys[i]), BX(ys[i + 1]), yt2, -3, f"{int(round((ys[i+1]-ys[i])*1000)):,}", 2.0)
    sh.dimh(BX(Y0), BX(Y1), yt2, -9, "38,000")
    sh.dimv(BZ(0), BZ(bunder(5.7)), BX(Y0), -6, f"기둥 약 {hum(bunder(5.7))}", 2.3)
    sh.text(BX(CROSS[0]), BZ(zb1) + 9 + 0, "", 2)
    # 교차통로 표시
    sh.rect(BX(CROSS[0]), BZ(0) - 14, (CROSS[1] - CROSS[0]) * kb, 14, fill="none", stroke="#a00", sw=0.25, dash="1.5 1")
    sh.text(BX((CROSS[0] + CROSS[1]) / 2), BZ(0) - 15.5, "교차통로 (기둥 없음)", 2.2, "middle", c="#a00")
    sh.text(BX(1.0), BZ(0) + 16, "북", 3.2, "middle", "bold"); sh.text(BX(38.0), BZ(0) + 16, "남 (정문)", 3.2, "middle", "bold")
    # 우측 높이표
    rows = [["위치", "높이(m)"],
            ["처마 보 하단(최저)", f"{EAVE_UNDER:.2f}"],
            ["기둥 상단 @C1", f"{bunder(5.7):.2f}"],
            ["용마루 보 상단", f"{Z_RIDGE:.2f}"],
            ["모듈 최고점", f"{Z_MAX:.2f}"]]
    sh.text(290, 196, "높이 일람", 3.4, weight="bold")
    table(sh, 290, 200, [52, 20], rows, 6.0, size=2.5)
    sh.text(290, 236, "유효높이 2.3 m 이상 확보 (주차장법)", 2.4, c="#555")
    sh.save("N-A02_단면도.svg", 2)


# ======================================================================
def sheet_struct():
    sh = K2("N-S01", "구  조  도", "1:100 / 1:50 / 1:25")
    sh.text(16, 24, "1. 지붕 골조 평면도 (FRAMING PLAN, 골조 2열 · 1 bay)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, oy = 32, 46
    Q = lambda x, y: (ox + (x - (CX - HALF)) * k, oy + (y - 7.8) * k)
    a, b = Q(CX - HALF, 7.8)
    sh.rect(a, b, ROOF_W * k, 6.8 * k, sw=0.25, dash="1 1", stroke="#888")
    for side in (-1, 1):
        for s in PURLIN_S:
            xx = CX + side * s * COS
            p = Q(xx, 7.8)
            sh.rect(p[0] - 0.4, p[1], 0.8, 6.8 * k, fill="#9aa0a6", sw=0.25)
    for fy in (7.8, 14.6):
        p = Q(CX - HALF, fy - 0.1)
        sh.rect(p[0], p[1] - 0.0, ROOF_W * k, 0.2 * k, fill="#555", sw=0.35)
        for cx_ in COL_X:
            c = Q(cx_ - 0.15, fy - 0.15)
            sh.rect(c[0], c[1], 0.3 * k, 0.3 * k, fill="url(#cut)", sw=0.7)
    # 가새: 지붕면 X 가새 (통로 위 패널)
    p0, p1 = Q(5.7, 7.8), Q(9.9, 14.6)
    sh.line(p0[0], p0[1], p1[0], p1[1], 0.3, c="#a33"); sh.line(p0[0], p1[1], p1[0], p0[1], 0.3, c="#a33")
    sh.text((p0[0] + p1[0]) / 2 + 12, (p0[1] + p1[1]) / 2 + 1, "BR1 Φ16 X가새", 2.4, "start", c="#a33")
    sh.text(Q(5.7, 0)[0] - 3, Q(0, 7.8)[1] - 2.5, "C1", 2.8, "end", "bold"); sh.text(Q(9.9, 0)[0] + 3, Q(0, 7.8)[1] - 2.5, "C2", 2.8, "start", "bold")
    sh.text(Q(CX - HALF, 0)[0] - 2, Q(0, 7.8)[1] + 1, "B1", 2.8, "end", "bold")
    sh.text(Q(CX - HALF + 0.8, 0)[0], Q(0, 7.8)[1] + 3.4 * k, "P1", 2.8, weight="bold")
    sh.dimh(Q(CX - HALF, 0)[0], Q(5.7, 0)[0], oy, -7, "4,900", 2.3)
    sh.dimh(Q(5.7, 0)[0], Q(9.9, 0)[0], oy, -7, "4,200", 2.3)
    sh.dimh(Q(9.9, 0)[0], Q(CX + HALF, 0)[0], oy, -7, "4,900", 2.3)
    sh.dimh(Q(CX - HALF, 0)[0], Q(CX + HALF, 0)[0], oy, -13, "14,000 (캔틸레버 4,900 + 4,200 + 4,900)")
    sh.dimv(oy, oy + 6.8 * k, ox, -7, "6,800")

    # --- 부재표 ---
    sh.text(206, 24, "2. 부재 리스트 (전체)", 4.0, weight="bold")
    rows = [["부호", "부재", "규격", "수량", "재질"],
            ["C1·C2", "기둥", "□-300×300×12  H≈2,930", "14", "SS275 HDG"],
            ["B1", "동서 보(연속)", "H-450×200×9×14  L≈14,050", "7", "SS275 HDG"],
            ["P1", "남북 도리", "C-200×75×20×3.2 (편측 6열)", "12열", "SGC400 도금"],
            ["BR1", "지붕 수평가새", "Φ16 라운드바+턴버클", "일식", "SS275 HDG"],
            ["BR2", "기둥열 수직가새", "L-100×100×10 (양단 구간)", "4조", "SS275 HDG"],
            ["BP1", "베이스 플레이트", "PL-500×500×28", "14", "SS275 HDG"],
            ["AB", "앵커볼트", "M24 L=800 (4본/주)", "56", "SS275 / 8.8"],
            ["F1~F7", "독립기초", "1,800×1,800×1,400", "14", "fck27 / SD400"],
            ["PV", "태양광 모듈", "590Wp 2,278×1,134", "192", "—"]]
    table(sh, 206, 28, [17, 31, 66, 14, 28], rows, 6.0, size=2.4)
    sh.text(206, 98, "3. 구조 개요 및 가정 (계획 단계 추정값)", 4.0, weight="bold")
    notes = ["① 통로 양단 2열 기둥 + 보 양측 4.9 m 캔틸레버 (균형 구조, 용마루 5°)",
             "② 골조 7열: y=1.0, 7.8, 14.6, 20.0, 26.0, 32.0, 38.0 (교차통로 회피)",
             "③ 고정 0.30 kN/㎡, 적설·풍속은 경주 기준값 확인 후 적용 (가정)",
             "④ 개방형 저경사 지붕: 풍상향·불균형 적설이 지배 → 기초 인발·전도 검토",
             "⑤ 개략: 기둥 하단 M≈130 kN·m, 독립기초 1,800×1,800×1,400 (가정)",
             "⑥ 기둥열(남북) 안정: 수직가새 BR2 + 지붕면 가새 BR1",
             "⑦ 기존 가로수·가로등·충전기 철거/이설 범위는 현장 확인",
             "⑧ 잔디블록 포장 하부 지반·배수 확인, 지반조사 및 구조계산 후 확정"]
    for i, n in enumerate(notes):
        sh.text(206, 105 + i * 5, n, 2.4)

    # --- 기초 1:50 ---
    sh.text(16, 150, "4. 기초 단면 상세 (F1)", 4.0, weight="bold")
    sh.text(16, 155, "SCALE 1:50", 2.6, c="#555")
    k5 = 20.0
    fx, fz0 = 70, 205
    fx_ = lambda y: fx + y * k5
    fz = lambda z: fz0 - z * k5
    sh.rect(fx_(-2.2), fz(0), 4.4 * k5, 1.8 * k5, fill="url(#soil)", stroke="none", sw=0)
    sh.line(fx_(-2.2), fz(0), fx_(2.2), fz(0), 0.7)
    sh.rect(fx_(-1.0), fz(-1.25), 2.0 * k5, 0.1 * k5, fill="#fff", sw=0.25)
    sh.rect(fx_(-0.9), fz(0.15), 1.8 * k5, 1.4 * k5, fill="url(#conc)", sw=0.5)
    sh.line(fx_(-0.8), fz(-1.15), fx_(0.8), fz(-1.15), 0.6, c="#a33")
    sh.line(fx_(-0.8), fz(-1.15), fx_(-0.8), fz(0.07), 0.6, c="#a33"); sh.line(fx_(0.8), fz(-1.15), fx_(0.8), fz(0.07), 0.6, c="#a33")
    for xs_ in (-0.17, 0.17):
        sh.line(fx_(xs_), fz(0.2), fx_(xs_), fz(-0.6), 0.5, dash="2 1", c="#333")
    sh.rect(fx_(-0.25), fz(0.178), 0.5 * k5, 0.028 * k5, fill="#2b2b2b", sw=0.3)
    poche(sh, [(fx_(-0.15), fz(0.178)), (fx_(0.15), fz(0.178)), (fx_(0.15), fz(1.1)), (fx_(-0.15), fz(1.1))])
    sh.line(fx_(-0.25), fz(1.13), fx_(0.25), fz(1.13), 0.3, dash="1 1")
    sh.dimv(fz(0.15), fz(-1.25), fx_(-0.9), -8, "1,400", 2.4)
    sh.text(fx_(0), fz(-1.25) + 6, "1,800 × 1,800 (평면)", 2.6, "middle")
    sh.leader(fx_(0.8), fz(-1.15), fx_(1.6), fz(-0.9), "하부철근 D22@150 양방향")
    sh.leader(fx_(0.17), fz(-0.4), fx_(1.6), fz(-0.2), "앵커볼트 M24 L=800")
    sh.leader(fx_(0.2), fz(0.19), fx_(1.4), fz(1.0), "BP1 PL-500×500×28")
    sh.leader(fx_(-0.15), fz(0.9), fx_(-1.3), fz(1.25), "C1 □-300×300×12", anchor="end")

    # --- 보-기둥 접합 1:25 ---
    sh.text(250, 150, "5. 보-기둥 접합부 (C1-B1)", 4.0, weight="bold")
    sh.text(250, 155, "SCALE 1:25 (개념도)", 2.6, c="#555")
    k2 = 40.0
    cx, cy = 330, 215
    poche(sh, [(cx - 0.15 * k2, cy), (cx + 0.15 * k2, cy), (cx + 0.15 * k2, cy - 0.95 * k2), (cx - 0.15 * k2, cy - 0.95 * k2)])
    sh.rect(cx - 0.25 * k2, cy - 0.98 * k2, 0.5 * k2, 0.03 * k2, fill="#555", sw=0.3)
    g = [f'<g transform="translate({cx:.2f},{cy - 0.98*k2:.2f}) rotate(5)">',
         f'<rect x="{-1.1*k2:.2f}" y="{-0.45*k2:.2f}" width="{2.2*k2:.2f}" height="{0.45*k2:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>',
         f'<rect x="{-0.25*k2:.2f}" y="{-0.45*k2-0.03*k2:.2f}" width="{0.5*k2:.2f}" height="{0.03*k2:.2f}" fill="#555"/>',
         "</g>"]
    sh.add("".join(g))
    for bxs in (-0.17, 0.17):
        sh.circ(cx + bxs * k2, cy - 0.965 * k2, 0.9, fill="#fff", sw=0.3)
    sh.leader(cx + 0.55 * k2, cy - 1.5 * k2, cx + 26, cy - 1.7 * k2, "B1 H-450×200×9×14")
    sh.leader(cx + 0.15 * k2, cy - 0.5 * k2, cx + 28, cy - 0.5 * k2, "C1 □-300×300×12")
    sh.leader(cx + 0.25 * k2, cy - 0.965 * k2, cx + 28, cy - 0.75 * k2, "캡플레이트 PL-450×450×25")
    sh.text(cx - 72, cy + 9, "※ 보는 캡플레이트 위 고장력볼트 4-M22 체결, 5° 경사 쐐기판", 2.3)
    sh.save("N-S01_구조도.svg", 3)


if __name__ == "__main__":
    sheet_plan(); sheet_section(); sheet_struct()
    print("done", OUT, f"{KWP:.1f} kWp  Zmax {Z_MAX:.2f}  Zridge {Z_RIDGE:.2f}  col {bunder(5.7):.2f}")
