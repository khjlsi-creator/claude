#!/usr/bin/env python3
"""한국원자력환경공단 본사 외부주차장(50면) 주차장형 태양광 캐노피 계획도면 - A3 SVG 3매."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_drawings as G
from gen_drawings import Sheet, table, poche, FONT

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "korad_drawings")
os.makedirs(OUT, exist_ok=True)

# ---------------- 설계 기본값 (m) ----------------
LEN, STALL, DEPTH, AISLE = 62.5, 2.5, 5.0, 6.0
Y_ROOF0, Y_ROOF1, Y_COL, Y_TOT = 6.0, 16.0, 11.0, 22.0       # 남북(y, 북→남)
COLS = [5.0 + 7.5 * i for i in range(8)]                     # 기둥 x
TH = math.radians(7)
TAN, COS = math.tan(TH), math.cos(TH)
MW, ML, MG = 1.134, 2.278, 0.02                               # 모듈
NMOD_X, NMOD_Y = 54, 4
MX0 = (LEN - (NMOD_X * MW + (NMOD_X - 1) * MG)) / 2
BEAM_H, PUR_H, MOD_T = 0.40, 0.15, 0.03
TIP_UNDER = 2.50
TIP_TOP = TIP_UNDER + BEAM_H / COS
SLOPE_LEN = (Y_ROOF1 - Y_ROOF0) / COS
S0 = (SLOPE_LEN - (NMOD_Y * ML + (NMOD_Y - 1) * MG)) / 2     # 경사방향 여백
KWP = NMOD_X * NMOD_Y * 0.590


def btop(y):  return TIP_TOP + (Y_ROOF1 - y) * TAN
def bunder(y): return btop(y) - BEAM_H / COS
def mod_row_y(r):  # 모듈 행 시작 y(수평 투영), 길이
    return Y_ROOF0 + (S0 + r * (ML + MG)) * COS, ML * COS
PURLIN_S = [S0 + r * (ML + MG) + f * ML for r in range(NMOD_Y) for f in (0.25, 0.75)]
PURLIN_Y = [Y_ROOF0 + s * COS for s in PURLIN_S]
Z_MAX = btop(Y_ROOF0 + S0 * COS) + (PUR_H + MOD_T) / COS


class KSheet(Sheet):
    def titleblock(self, n):
        self.rect(10, 10, 400, 277, sw=0.7); self.rect(12, 12, 396, 273, sw=0.2)
        y0 = 262
        self.rect(10, y0, 400, 25, sw=0.5)
        for xv in (130, 285, 345):
            self.line(xv, y0, xv, 287, 0.4)
        self.text(14, y0 + 6, "공사명", 2.4, c="#555")
        self.text(14, y0 + 12, "본사 외부주차장 태양광 캐노피", 4.4, weight="bold")
        self.text(14, y0 + 17.5, "한국원자력환경공단 (경북 경주시 충효천길 19)", 2.8)
        self.text(14, y0 + 22.5, f"주차 50면 · 지붕 625㎡ · {KWP:.1f} kWp", 2.8)
        self.text(134, y0 + 6, "도면명", 2.4, c="#555")
        self.text(134, y0 + 17, self.title, 7.5, weight="bold")
        self.text(289, y0 + 6, "축척", 2.4, c="#555")
        self.text(289, y0 + 15, self.scale, 3.8, weight="bold")
        self.text(289, y0 + 22, "단위: m 또는 mm (표기 따름)", 2.4)
        self.text(349, y0 + 6, "도면번호", 2.4, c="#555")
        self.text(349, y0 + 17, f"{self.code} ({n}/3)", 6.0, weight="bold")
        self.text(349, y0 + 23.5, "※ 계획도면 · 실측·구조검토 후 확정", 2.1, c="#a00")

    def save(self, name, n):
        self.titleblock(n)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" '
               f'font-family="{FONT}">{self.defs}<rect width="420" height="297" fill="#fff"/>' + "".join(self.e) + "</svg>")
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)


def hum(v): return f"{round(v * 1000 / 10) * 10:,}"


# ======================================================================
def sheet_plan():
    sh = KSheet("K-A01", "평  면  도", "1:200 / 1:150")
    sh.text(16, 24, "1. 주차장 배치 및 태양광 캐노피 평면도 (SITE & ROOF PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:200  ·  주차 50면(25면×2열), 통로 6.0 m, 캐노피 62.5×10.0 m", 2.6, c="#555")
    k = 5.0
    ox, oy = 30, 52
    P = lambda x, y: (ox + x * k, oy + y * k)
    a, b = P(0, 0)
    sh.rect(a, b, LEN * k, Y_TOT * k, fill="#efefef", stroke="#999", sw=0.3)
    # 주차면
    for row, off in ((Y_ROOF0, 0), (Y_COL, 25)):
        for i in range(25):
            x, y = P(i * STALL, row)
            sh.rect(x, y, STALL * k, DEPTH * k, fill="#fff", stroke="#777", sw=0.12)
            sh.text(x + STALL * k / 2, y + DEPTH * k - 1.2, str(i + 1 + off), 2.0, "middle", c="#666")
    # 모듈
    ax, ay = P(0, Y_ROOF0)
    sh.rect(ax, ay, LEN * k, (Y_ROOF1 - Y_ROOF0) * k, fill="#bcd3e6", stroke="#1f4e79", sw=0.45, extra='fill-opacity="0.75"')
    for i in range(NMOD_X + 1):
        xx = MX0 + i * (MW + MG) - (MG / 2 if i else 0)
        if 0 <= xx <= LEN:
            sh.line(ox + xx * k, ay, ox + xx * k, ay + 10 * k, 0.07, c="#4c7ba3")
    for r in range(NMOD_Y + 1):
        yy = Y_ROOF0 + (S0 + r * (ML + MG)) * COS
        sh.line(ax, oy + yy * k, ax + LEN * k, oy + yy * k, 0.1, c="#4c7ba3")
    # 기둥
    for i, x in enumerate(COLS):
        px, py = P(x, Y_COL)
        sh.rect(px - 1.2, py - 1.2, 2.4, 2.4, fill="#111", sw=0.2)
    sh.line(ax, oy + Y_COL * k, ax + LEN * k, oy + Y_COL * k, 0.2, dash="3 1.5 0.6 1.5", c="#a00")
    sh.text(ax + 2, oy + Y_COL * k - 1.0, "기둥열 (T형 1주식, 지붕 분기선)", 2.2, c="#a00")
    # 통로 표기
    sh.text(ox + LEN * k / 2, oy + 3.0 * k + 1, "통로 6.0 m (북측)", 2.6, "middle", c="#666")
    sh.text(ox + LEN * k / 2, oy + 19.0 * k + 1, "통로 6.0 m (남측)", 2.6, "middle", c="#666")
    # 경사 방향 화살표
    for xx in (12.0, 33.0, 52.0):
        p1, p2 = P(xx, 7.0), P(xx, 9.5)
        sh.line(p1[0], p1[1], p2[0], p2[1], 0.4, extra='marker-end="url(#arr)"')
    sh.text(P(33, 7)[0] + 2, P(33, 7)[1] + 3, "7° 하향", 2.2)
    # 절단선 A-A (x=20, 기둥) / B-B (y=11, 북향)
    ax1 = P(20.0, 0)[0]
    sh.line(ax1, oy - 3, ax1, oy + Y_TOT * k + 3, 0.45, dash="6 1.5 1 1.5")
    sh.line(ax1, oy - 3, ax1 + 7, oy - 3, 0.6, extra='marker-end="url(#arr)"')
    sh.line(ax1, oy + Y_TOT * k + 3, ax1 + 7, oy + Y_TOT * k + 3, 0.6, extra='marker-end="url(#arr)"')
    sh.text(ax1 - 1.5, oy - 4, "A", 3.8, "end", "bold"); sh.text(ax1 - 1.5, oy + Y_TOT * k + 7, "A", 3.8, "end", "bold")
    by = oy + Y_COL * k
    sh.line(ox - 4, by, ox + LEN * k + 4, by, 0.0)
    for xx in (ox - 4, ox + LEN * k + 4):
        sh.line(xx, by, xx, by - 7, 0.6, extra='marker-end="url(#arr)"')
    sh.text(ox - 5.5, by + 4, "B", 3.8, "end", "bold"); sh.text(ox + LEN * k + 5.5, by + 4, "B", 3.8, "start", "bold")
    # 치수 (상단)
    xs = [0] + COLS + [LEN]
    for i in range(len(xs) - 1):
        sh.dimh(P(xs[i], 0)[0], P(xs[i + 1], 0)[0], oy, -7, f"{int((xs[i+1]-xs[i])*1000):,}", 2.3)
    sh.dimh(P(0, 0)[0], P(LEN, 0)[0], oy, -14, "62,500 (25면 × 2,500)")
    # 그리드 버블
    for i, x in enumerate(COLS):
        cx, cy = P(x, 0)[0], oy + 4.8 * k
        sh.circ(cx, cy, 3, sw=0.3); sh.text(cx, cy + 1.1, f"X{i+1}", 2.6, "middle", "bold")
    # 좌/우 치수
    xl = P(0, 0)[0]
    sh.dimv(P(0, 0)[1], P(0, 6)[1], xl, -7, "6,000", 2.3)
    sh.dimv(P(0, 6)[1], P(0, 11)[1], xl, -7, "5,000", 2.3)
    sh.dimv(P(0, 11)[1], P(0, 16)[1], xl, -7, "5,000", 2.3)
    sh.dimv(P(0, 16)[1], P(0, 22)[1], xl, -7, "6,000", 2.3)
    sh.dimv(P(0, 0)[1], P(0, 22)[1], xl, -14, "22,000")
    sh.north(ox + LEN * k + 16, oy + 12)
    # 범례
    lx = ox + LEN * k + 7
    sh.text(lx, oy + 30, "범 례", 2.8, weight="bold")
    sh.rect(lx, oy + 33, 6, 3.5, fill="#bcd3e6", stroke="#1f4e79"); sh.text(lx + 8, oy + 36, "PV 모듈 지붕", 2.4)
    sh.rect(lx, oy + 39, 2.4, 2.4, fill="#111"); sh.text(lx + 8, oy + 41.2, "강관 기둥 C1~C8", 2.4)
    sh.rect(lx, oy + 44, 6, 3.5, fill="#fff", stroke="#777"); sh.text(lx + 8, oy + 47, "주차면 2.5×5.0", 2.4)

    # ---- 상세 평면 (2 bay) 1:150 ----
    sh.text(16, 169, "2. 모듈·골조 배치 상세 (X1~X3 구간)", 4.0, weight="bold")
    sh.text(16, 173.5, "SCALE 1:150", 2.6, c="#555")
    k2 = 1000 / 150.0
    ox2, oy2 = 48, 187
    Q = lambda x, y: (ox2 + (x - 5) * k2, oy2 + (y - 6) * k2)
    qa, qb = Q(5, 6)
    sh.rect(qa, qb, 15 * k2, 10 * k2, sw=0.5)
    for i in range(NMOD_X):
        x0 = MX0 + i * (MW + MG)
        if x0 >= 5 and x0 + MW <= 20:
            for r in range(NMOD_Y):
                yy, hh = mod_row_y(r)
                px, py = Q(x0, yy)
                sh.rect(px, py, MW * k2, hh * k2, fill="#cfe0ee", stroke="#1f4e79", sw=0.2)
    for yy in PURLIN_Y:
        p = Q(5, yy)
        sh.line(p[0], p[1], p[0] + 15 * k2, p[1], 0.3, dash="2 1", c="#444")
    for x in COLS[:3]:
        p = Q(x - 0.1, 6)
        sh.rect(p[0], p[1], 0.2 * k2, 10 * k2, sw=0.3, dash="2 1", stroke="#444")
        c = Q(x - 0.2, Y_COL - 0.2)
        sh.rect(c[0], c[1], 0.4 * k2, 0.4 * k2, fill="url(#cut)", sw=0.5)
    sh.dimh(Q(5, 0)[0], Q(12.5, 0)[0], oy2, -8, "7,500"); sh.dimh(Q(12.5, 0)[0], Q(20, 0)[0], oy2, -8, "7,500")
    sh.dimv(oy2, oy2 + 10 * k2, ox2, -8, "10,000")
    sh.text(Q(5, 0)[0] + 2, oy2 + 10 * k2 + 5, "※ 모듈 2,278×1,134, 54열×4행 = 216매 (본 구간은 일부)", 2.4)
    sh.line(Q(20, 6)[0] + 1.5, qb - 2, Q(20, 6)[0] + 1.5, qb + 10 * k2 + 2, 0.2, dash="1 1")

    # ---- 개요표 ----
    tx, ty = 172, 182
    sh.text(tx, ty - 3, "3. 설계 개요 및 면적 산정", 4.0, weight="bold")
    rows = [["항목", "내용"],
            ["대상지", "한국원자력환경공단 본사 외부주차장 (부지 약 40,435㎡ 중 주차장)"],
            ["주차 계획", "50면 = 25면 × 2열 (등 맞댐), 2.5×5.0 m 직각주차, 통로 6.0 m ×2"],
            ["주차장 산정면적", "62.5 × 22.0 = 1,375 ㎡ (통로 포함) ※ 가정, 실측 보정 필요"],
            ["캐노피(수광) 면적", "62.5 × 10.0 = 625 ㎡ (주차 5.0 m ×2열 전부 덮음)"],
            ["PV 모듈 / 용량", f"590Wp × 216EA (54×4) = 약 {KWP:.1f} kWp (연 약 165 MWh 추정)"],
            ["구조 형식", "T형 중앙 1주 · 양측 5.0 m 캔틸레버, 기둥 8본 @7.5 m"],
            ["지붕 경사/방위", "7° 단경사, 남향 하향 (북 높음 · 남 낮음)"],
            ["높이", f"남측 최저 2.50 m / 북측 모듈 최고 약 {Z_MAX:.2f} m"]]
    table(sh, tx, ty, [34, 202], rows, 6.2, size=2.55)
    sh.text(tx, ty + 6.2 * 9 + 5, "※ 실제 주차장 형상·면적은 위성영상(Google Maps) 및 현장 실측으로 확정 후 배치 조정.", 2.5, c="#a00")
    sh.save("K-A01_평면도.svg", 1)


# ======================================================================
def cut_group(sh, ox, gy, k, x_from_y, y0, y1, extra_poche=True):
    """A-A 지붕(보·도리·모듈) 회전 그룹 출력."""
    pass


def sheet_section():
    sh = KSheet("K-A02", "단  면  도", "1:100 / 1:200")
    sh.text(16, 24, "1. A-A 단면도 (남북 방향, 기둥 X3 위치 · 동측에서 본 모습)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, gy = 40, 122
    X = lambda y: ox + y * k
    Z = lambda z: gy - z * k
    sh.rect(X(-1), Z(0), (Y_TOT + 2) * k, 2.4 * k, fill="url(#soil)", stroke="none", sw=0)
    sh.line(X(-1), Z(0), X(Y_TOT + 1), Z(0), 0.7)
    sh.text(X(Y_TOT + 1), Z(0) - 1.5, "GL ±0", 2.4, "end")
    # 차량 (측면 실루엣, 길이 4.7 높이 1.5)
    for y0 in (6.15, 11.15):
        sh.rect(X(y0), Z(1.5), 4.7 * k, 1.2 * k, fill="#ddd", stroke="#777", sw=0.25, extra='rx="2.5"')
        sh.circ(X(y0 + 0.95), Z(0.28), 2.6, fill="#888", sw=0.2); sh.circ(X(y0 + 3.75), Z(0.28), 2.6, fill="#888", sw=0.2)
    # 주차 구획 경계 표기
    for yy in (6, 11, 16):
        sh.line(X(yy), Z(0), X(yy), Z(0) + 2.0, 0.3)
    # 기초
    sh.rect(X(Y_COL - 1.3), Z(0.2), 2.6 * k, 1.8 * k, fill="url(#conc)", sw=0.5)
    sh.rect(X(Y_COL - 1.4), Z(-1.6), 2.8 * k, 0.1 * k, fill="#fff", sw=0.25)
    # 기둥
    zc = bunder(Y_COL) + 0.04
    poche(sh, [(X(Y_COL - 0.2), Z(0.2)), (X(Y_COL + 0.2), Z(0.2)), (X(Y_COL + 0.2), Z(zc)), (X(Y_COL - 0.2), Z(zc))])
    # 지붕 그룹
    tz = btop(Y_ROOF0)
    L = SLOPE_LEN
    g = [f'<g transform="translate({X(Y_ROOF0):.2f},{Z(tz):.2f}) rotate(7)">']
    g.append(f'<rect x="0" y="0" width="{L*k:.2f}" height="{BEAM_H*k:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.25"/>')
    for s in PURLIN_S:
        g.append(f'<rect x="{(s-0.03)*k:.2f}" y="{-PUR_H*k:.2f}" width="{0.065*k:.2f}" height="{PUR_H*k:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.15"/>')
    for r in range(NMOD_Y):
        u = S0 + r * (ML + MG)
        g.append(f'<rect x="{u*k:.2f}" y="{-(PUR_H+MOD_T)*k:.2f}" width="{ML*k:.2f}" height="{MOD_T*k:.2f}" fill="#1f4e79" stroke="#0d2740" stroke-width="0.15"/>')
    g.append("</g>")
    sh.add("".join(g))
    # 치수
    sh.dimv(Z(0), Z(TIP_UNDER), X(Y_ROOF1), 11, "최저 2,500")
    sh.dimv(Z(0), Z(Z_MAX), X(Y_ROOF0), -11, f"최고 약 {hum(Z_MAX)}")
    sh.dimv(Z(0), Z(bunder(Y_COL)), X(Y_COL), -15, f"기둥 약 {hum(bunder(Y_COL))}") if False else None
    ytop = Z(Z_MAX) - 3
    sh.dimh(X(0), X(6), ytop, -4, "6,000", 2.3)
    sh.dimh(X(6), X(11), ytop, -4, "5,000", 2.3); sh.dimh(X(11), X(16), ytop, -4, "5,000", 2.3)
    sh.dimh(X(16), X(22), ytop, -4, "6,000", 2.3)
    sh.dimh(X(0), X(22), ytop, -11, "22,000")
    sh.text(X(0.3), Z(Z_MAX) + 7, "북 N", 3.4, weight="bold"); sh.text(X(21.7), Z(Z_MAX) + 7, "남 S", 3.4, "end", "bold")
    sh.text(X(Y_COL - 1.4), Z(-1.6) + 11, "※ 기초는 지반조건 확인 후 확정 (가정: 2,600×2,600×1,800)", 2.2)
    # 지시선
    sh.leader(X(11.0), Z(1.8), X(14.0), Z(1.95), "C1 □-400×400×12")
    sh.leader(X(7.5), Z(btop(7.5) - 0.2), X(2.4), Z(3.2), "B1 H-400×200×8×13", anchor="end")
    sh.leader(X(13.0), Z(btop(13.0) + 0.07), X(17.0), Z(3.5), "P1 C-150×65×20×3.2")
    sh.leader(X(9.5), Z(btop(9.5) + 0.19), X(17.0), Z(3.95), "PV 모듈 590Wp ×4매(경사방향)")
    sh.leader(X(Y_COL + 0.3), Z(-0.8), X(14.0), Z(-0.8), "F1 독립기초")
    sh.text(X(17.2), Z(3.0), "경사 7°", 2.8, weight="bold")
    sh.text(X(8.3), Z(2.4), "북측 주차 (2.5×5.0)", 2.2, "middle", c="#555")
    sh.text(X(13.3), Z(2.4) + 5.5, "남측 주차", 2.2, "middle", c="#555")

    # --- 우측: 높이 일람 ---
    rows = [["위치", "높이(m)"],
            ["남측 보 하단(최저)", f"{TIP_UNDER:.2f}"],
            ["기둥 상단(보 하단 @C1)", f"{bunder(Y_COL):.2f}"],
            ["북측 보 하단", f"{bunder(Y_ROOF0):.2f}"],
            ["북측 보 상단", f"{btop(Y_ROOF0):.2f}"],
            ["모듈 최고점", f"{Z_MAX:.2f}"]]
    sh.text(290, 40, "높이 일람", 3.4, weight="bold")
    table(sh, 290, 44, [52, 20], rows, 6.0, size=2.5)
    sh.text(290, 86, "유효높이 2.3 m 이상 확보 (주차장법)", 2.4, c="#555")

    # --- B-B ---
    sh.text(16, 160, "2. B-B 종단면도 (기둥열 y=11.0, 북향)", 4.2, weight="bold")
    sh.text(16, 165, "SCALE 1:200", 2.6, c="#555")
    kb = 5.0
    bx0, bgy = 30, 228
    BX = lambda x: bx0 + x * kb
    BZ = lambda z: bgy - z * kb
    sh.rect(BX(-1), BZ(0), (LEN + 2) * kb, 11, fill="url(#soil)", stroke="none", sw=0)
    sh.line(BX(-1), BZ(0), BX(LEN + 1), BZ(0), 0.6)
    zb0, zb1 = btop(Y_COL), btop(Y_ROOF0 + S0 * COS) + (PUR_H + MOD_T) / COS
    sh.rect(BX(0), BZ(zb1), LEN * kb, (zb1 - zb0) * kb, fill="#cfe0ee", stroke="#1f4e79", sw=0.35)
    for i in range(NMOD_X + 1):
        xx = MX0 + i * (MW + MG)
        sh.line(BX(xx), BZ(zb1), BX(xx), BZ(zb0), 0.08, c="#4c7ba3")
    for i, x in enumerate(COLS):
        sh.rect(BX(x - 1.3), BZ(0.2), 2.6 * kb, 1.8 * kb, sw=0.3, dash="2 1", stroke="#555")
        poche(sh, [(BX(x - 0.2), BZ(0.2)), (BX(x + 0.2), BZ(0.2)), (BX(x + 0.2), BZ(bunder(Y_COL))), (BX(x - 0.2), BZ(bunder(Y_COL)))])
        poche(sh, [(BX(x - 0.1), BZ(bunder(Y_COL))), (BX(x + 0.1), BZ(bunder(Y_COL))), (BX(x + 0.1), BZ(btop(Y_COL))), (BX(x - 0.1), BZ(btop(Y_COL)))])
        sh.text(BX(x), BZ(zb1) - 1.5, f"X{i+1}", 2.6, "middle", "bold")
    xs = [0] + COLS + [LEN]
    ytop2 = BZ(zb1) - 6
    for i in range(len(xs) - 1):
        sh.dimh(BX(xs[i]), BX(xs[i + 1]), ytop2, -3, f"{int((xs[i+1]-xs[i])*1000):,}", 2.2)
    sh.dimh(BX(0), BX(LEN), ytop2, -9, "62,500")
    sh.dimv(BZ(0), BZ(bunder(Y_COL)), BX(0), -6, f"기둥 약 {hum(bunder(Y_COL))}", 2.3)
    sh.text(BX(LEN) - 1, BZ(0) + 17, "※ 점선: 독립기초(지중), 하부면은 북측으로 올라가는 모듈 하면", 2.3, "end", c="#555")
    sh.save("K-A02_단면도.svg", 2)


# ======================================================================
def sheet_struct():
    sh = KSheet("K-S01", "구  조  도", "1:100 / 1:50 / 1:25")
    sh.text(16, 24, "1. 지붕 골조 평면도 (FRAMING PLAN, X1~X3)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    ox, oy = 42, 46
    Q = lambda x, y: (ox + (x - 5) * k, oy + (y - 6) * k)
    a, b = Q(5, 6)
    sh.rect(a, b, 15 * k, 10 * k, sw=0.25, dash="1 1", stroke="#888")
    for yy in PURLIN_Y:
        p = Q(5, yy)
        sh.rect(p[0], p[1] - 0.45, 15 * k, 0.9, fill="#9aa0a6", sw=0.25)
    for x in COLS[:3]:
        p = Q(x - 0.1, 6)
        sh.rect(p[0], p[1], 0.2 * k, 10 * k, fill="#555", sw=0.35)
        c = Q(x - 0.2, Y_COL - 0.2)
        sh.rect(c[0], c[1], 0.4 * k, 0.4 * k, fill="url(#cut)", sw=0.7)
    # X 가새 (북측 첫 구간)
    y_a, y_b = PURLIN_Y[0], PURLIN_Y[1]
    p0, p1, p2, p3 = Q(5, y_a), Q(12.5, y_b), Q(5, y_b), Q(12.5, y_a)
    sh.line(p0[0], p0[1], p1[0], p1[1], 0.3, c="#a33"); sh.line(p2[0], p2[1], p3[0], p3[1], 0.3, c="#a33")
    sh.text((p0[0] + p1[0]) / 2, p0[1] - 2.5, "BR1 Φ16 X가새", 2.4, "middle", c="#a33")
    for i, x in enumerate(COLS[:3]):
        sh.text(Q(x, 6)[0], b - 2.5, f"X{i+1}", 3, "middle", "bold")
        sh.text(Q(x, 6)[0] + 2.2, Q(x, 7.5)[1], "B1", 2.8, weight="bold")
        sh.text(Q(x, 6)[0] + 2.2, Q(x, 10.3)[1] - 3, f"C{i+1}", 2.8, weight="bold")
    sh.text(Q(20, 0)[0] + 2, Q(0, PURLIN_Y[3])[1] + 1, "P1", 2.8, weight="bold")
    sh.dimh(Q(5, 0)[0], Q(12.5, 0)[0], oy, -12, "7,500"); sh.dimh(Q(12.5, 0)[0], Q(20, 0)[0], oy, -12, "7,500")
    sh.dimv(oy, oy + 10 * k, ox, -8, "10,000 (캔틸레버 5,000 + 5,000)")
    sh.dimv(Q(0, PURLIN_Y[0])[1], Q(0, PURLIN_Y[1])[1], Q(20, 0)[0], 10, "≈1,140", 2.2)
    sh.dimv(Q(0, PURLIN_Y[1])[1], Q(0, PURLIN_Y[2])[1], Q(20, 0)[0], 10, "≈1,160", 2.2)

    # --- 부재표 ---
    sh.text(212, 24, "2. 부재 리스트", 4.0, weight="bold")
    rows = [["부호", "부재", "규격", "수량", "재질"],
            ["C1~C8", "기둥", "□-400×400×12  H≈3,110", "8", "SS275 HDG"],
            ["B1", "캔틸레버 보", "H-400×200×8×13  L≈10,080", "8", "SS275 HDG"],
            ["P1", "도리", "C-150×65×20×3.2 (8열 연속)", "8열", "SGC400 도금"],
            ["BR1", "지붕 수평가새", "Φ16 라운드바+턴버클", "일식", "SS275 HDG"],
            ["BR2", "기둥열 수직가새", "L-100×100×10 (양단부 구간)", "4조", "SS275 HDG"],
            ["BP1", "베이스 플레이트", "PL-700×700×32", "8", "SS275 HDG"],
            ["AB", "앵커볼트", "M30 L=900 (8본/주)", "64", "SS275 / 8.8"],
            ["F1", "독립기초", "2,600×2,600×1,800", "8", "fck27 / SD400"],
            ["PV", "태양광 모듈", "590Wp 2,278×1,134×30", "216", "—"]]
    table(sh, 212, 28, [17, 30, 66, 14, 28], rows, 6.0, size=2.4)
    sh.text(212, 98, "3. 구조 개요 및 가정 (계획 단계 추정값)", 4.0, weight="bold")
    notes = ["① T형 중앙 1주 캔틸레버 골조, 7.5 m 간격 8개 열, 보 양측 5.0 m 외팔",
             "② 고정 0.30 kN/㎡, 적설·풍속은 경주 지역 기준값 확인 후 적용 (가정)",
             "③ 개방형 경사지붕: 풍상향(uplift)·불균형 적설 조합이 지배 → 기초 인발·전도 검토",
             "④ 개략: 기둥 하단 M≈250 kN·m (불균형 하중), 독립기초 약 2,600×2,600×1,800",
             "⑤ 면외(기둥열) 안정은 수직가새 BR2 + 지붕면 수평가새 BR1 로 확보",
             "⑥ 지반조사·구조계산 후 부재·기초 확정 (구조기술사 검토 필수)",
             "⑦ 강재 용융아연도금, 용접부 보수. 접지: 기둥 전열 연결 + 모듈 본딩",
             "⑧ 방폐물 관리시설 인접 사업장이므로 보안·출입구역·인허가는 공단 협의"]
    for i, n in enumerate(notes):
        sh.text(212, 105 + i * 5, n, 2.4)

    # --- 기초 상세 1:50 ---
    sh.text(16, 160, "4. 기초 단면 상세 (F1)", 4.0, weight="bold")
    sh.text(16, 165, "SCALE 1:50", 2.6, c="#555")
    k5 = 20.0
    fx, fz0 = 68, 212
    fx_ = lambda y: fx + y * k5
    fz = lambda z: fz0 - z * k5
    sh.rect(fx_(-2.2), fz(0), 4.4 * k5, 2.0 * k5, fill="url(#soil)", stroke="none", sw=0)
    sh.line(fx_(-2.2), fz(0), fx_(2.2), fz(0), 0.7)
    sh.rect(fx_(-1.4), fz(-1.6), 2.8 * k5, 0.1 * k5, fill="#fff", sw=0.25)
    sh.rect(fx_(-1.3), fz(0.2), 2.6 * k5, 1.8 * k5, fill="url(#conc)", sw=0.5)
    sh.line(fx_(-1.2), fz(-1.5), fx_(1.2), fz(-1.5), 0.6, c="#a33")
    sh.line(fx_(-1.2), fz(-1.5), fx_(-1.2), fz(0.1), 0.6, c="#a33"); sh.line(fx_(1.2), fz(-1.5), fx_(1.2), fz(0.1), 0.6, c="#a33")
    for xs_ in (-0.26, 0.26):
        sh.line(fx_(xs_), fz(0.25), fx_(xs_), fz(-0.7), 0.5, dash="2 1", c="#333")
    sh.rect(fx_(-0.35), fz(0.232), 0.7 * k5, 0.032 * k5, fill="#2b2b2b", sw=0.3)
    poche(sh, [(fx_(-0.2), fz(0.232)), (fx_(0.2), fz(0.232)), (fx_(0.2), fz(1.3)), (fx_(-0.2), fz(1.3))])
    sh.line(fx_(-0.3), fz(1.33), fx_(0.3), fz(1.33), 0.3, dash="1 1")
    sh.dimh(fx_(-1.3), fx_(1.3), fz(-1.6), 7, "2,600", 2.4)
    sh.dimv(fz(0.2), fz(-1.6), fx_(-1.3), -8, "1,800", 2.4)
    sh.leader(fx_(1.2), fz(-1.5), fx_(1.8), fz(-1.0), "하부철근 D22@150 양방향")
    sh.leader(fx_(0.26), fz(-0.5), fx_(1.8), fz(-0.2), "앵커볼트 M30 L=900")
    sh.leader(fx_(0.3), fz(0.25), fx_(1.4), fz(1.2), "BP1 PL-700×700×32 + 그라우트")
    sh.leader(fx_(-0.2), fz(1.0), fx_(-1.45), fz(1.4), "C1 □-400×400×12", anchor="end")
    sh.text(fx_(-2.1), fz(-1.9) + 0, "GL ±0 (지반 확인 필요)", 2.2)

    # --- 보-기둥 접합 1:20 ---
    sh.text(250, 160, "5. 보-기둥 접합부 (C1-B1)", 4.0, weight="bold")
    sh.text(250, 165, "SCALE 1:25 (개념도)", 2.6, c="#555")
    k2 = 40.0
    cx, cy = 335, 228
    # 기둥
    poche(sh, [(cx - 0.2 * k2, cy), (cx + 0.2 * k2, cy), (cx + 0.2 * k2, cy - 0.9 * k2), (cx - 0.2 * k2, cy - 0.9 * k2)])
    sh.rect(cx - 0.3 * k2, cy - 0.93 * k2, 0.6 * k2, 0.03 * k2, fill="#555", sw=0.3)
    g = [f'<g transform="translate({cx:.2f},{cy - 0.93*k2:.2f}) rotate(7)">',
         f'<rect x="{-1.0*k2:.2f}" y="{-0.4*k2:.2f}" width="{2.0*k2:.2f}" height="{0.4*k2:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>',
         f'<rect x="{-0.3*k2:.2f}" y="{-0.4*k2-0.03*k2:.2f}" width="{0.6*k2:.2f}" height="{0.03*k2:.2f}" fill="#555" stroke="#111" stroke-width="0.2"/>',
         f'<rect x="{-0.5*k2:.2f}" y="{-0.4*k2-0.19*k2:.2f}" width="{0.065*k2:.2f}" height="{0.15*k2:.2f}" fill="#2b2b2b"/>',
         f'<rect x="{0.43*k2:.2f}" y="{-0.4*k2-0.19*k2:.2f}" width="{0.065*k2:.2f}" height="{0.15*k2:.2f}" fill="#2b2b2b"/>',
         "</g>"]
    sh.add("".join(g))
    for bxs in (-0.2, 0.2):
        sh.circ(cx + bxs * k2, cy - 0.915 * k2, 0.9, fill="#fff", sw=0.3)
    sh.leader(cx + 0.3 * k2, cy - 1.25 * k2, cx + 22, cy - 1.45 * k2, "B1 H-400×200×8×13")
    sh.leader(cx + 0.2 * k2, cy - 0.5 * k2, cx + 30, cy - 0.5 * k2, "C1 □-400×400×12")
    sh.leader(cx + 0.3 * k2, cy - 0.915 * k2, cx + 30, cy - 0.7 * k2, "캡플레이트 PL-600×600×25")
    sh.text(cx - 70, cy + 9, "※ 보는 캡플레이트 위에 고장력볼트 4-M24로 체결, 7° 경사 쐐기판", 2.3)
    sh.save("K-S01_구조도.svg", 3)


if __name__ == "__main__":
    sheet_plan(); sheet_section(); sheet_struct()
    print("done", OUT, f"{KWP:.1f} kWp", f"Zmax {Z_MAX:.2f}")
