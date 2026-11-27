#!/usr/bin/env python3
"""주차장형 지붕 태양광(카포트) 계획 도면 생성기 - A3 SVG 3매 (평면도/단면도/구조도)."""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drawings")
os.makedirs(OUT, exist_ok=True)

FONT = "'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo','WenQuanYi Zen Hei',sans-serif"
S = 40.0  # 1:25 -> 40 mm/m on A3 sheet
TH = math.radians(10)
TAN, COS, SIN = math.tan(TH), math.cos(TH), math.sin(TH)

# ---------------- 설계 기본값 (m) ----------------
L_ROOF, W_ROOF = 4.0, 2.5            # 지붕 4.0 x 2.5 = 10.0 m2
COL_X = (0.5, 3.5)                   # 기둥(보) x 위치
COL_Y = 0.25                         # 기둥 중심 (북측 배면)
PURLIN_Y = (0.68, 1.82)
MOD_W, MOD_L = 1.134, 2.278          # 모듈 (가로, 세로)
MOD_GAP = 0.02
TIP_UNDER = 2.50                     # 최저 높이(보 하단, 남측 끝)
BEAM_H, PUR_H, MOD_T = 0.150, 0.100, 0.030


def beam_top(y):  # 보 상단 z (지붕 경사 10°, 북 높음-남 낮음)
    return TIP_UNDER + BEAM_H / COS + (W_ROOF - y) * TAN


def beam_under(y):
    return beam_top(y) - BEAM_H / COS


class Sheet:
    def __init__(self, code, title, scale):
        self.e = []
        self.code, self.title, self.scale = code, title, scale
        self.defs = """
<defs>
 <pattern id="soil" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="3" stroke="#777" stroke-width="0.2"/></pattern>
 <pattern id="conc" width="2.2" height="2.2" patternUnits="userSpaceOnUse"><circle cx="0.5" cy="0.5" r="0.2" fill="#888"/><circle cx="1.6" cy="1.5" r="0.15" fill="#888"/></pattern>
 <pattern id="cut" width="1.2" height="1.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.2" stroke="#222" stroke-width="0.35"/></pattern>
 <marker id="arr" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="#111"/></marker>
</defs>"""

    def add(self, s): self.e.append(s)

    def line(self, x1, y1, x2, y2, w=0.35, dash=None, c="#111", extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}"{d} {extra}/>')

    def rect(self, x, y, w, h, fill="none", stroke="#111", sw=0.35, dash=None, extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')

    def poly(self, pts, fill="none", stroke="#111", sw=0.35, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.add(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circ(self, x, y, r, fill="none", stroke="#111", sw=0.3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=3.0, anchor="start", weight="normal", rot=0, c="#111"):
        t = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}"{t}>{str(s).replace("&", "&amp;")}</text>')

    # ---- 치수 ----
    def dimh(self, x1, x2, yref, off, label, size=2.7):
        yd = yref + off
        sg = 1 if off > 0 else -1
        for x in (x1, x2):
            self.line(x, yref + sg * 1.2, x, yd + sg * 1.8, 0.15, c="#555")
            self.line(x - 0.9, yd + 0.9, x + 0.9, yd - 0.9, 0.4)
        self.line(x1 - 1.5, yd, x2 + 1.5, yd, 0.2)
        self.text((x1 + x2) / 2, yd - 0.9, label, size, "middle")

    def dimv(self, y1, y2, xref, off, label, size=2.7):
        xd = xref + off
        sg = 1 if off > 0 else -1
        for y in (y1, y2):
            self.line(xref + sg * 1.2, y, xd + sg * 1.8, y, 0.15, c="#555")
            self.line(xd - 0.9, y + 0.9, xd + 0.9, y - 0.9, 0.4)
        self.line(xd, y1 - 1.5, xd, y2 + 1.5, 0.2)
        self.text(xd - 0.9, (y1 + y2) / 2, label, size, "middle", rot=-90)

    def leader(self, x1, y1, x2, y2, label, size=2.7, anchor="start"):
        self.line(x1, y1, x2, y2, 0.2)
        self.circ(x1, y1, 0.5, fill="#111", sw=0.1)
        dx = 1.2 if anchor == "start" else -1.2
        self.text(x2 + dx, y2 + 0.9, label, size, anchor)

    def north(self, x, y):
        self.circ(x, y, 5, sw=0.3)
        self.poly([(x, y - 5), (x - 2.2, y + 3), (x, y + 1.5), (x + 2.2, y + 3)], fill="#111")
        self.text(x, y - 6.5, "N", 3.5, "middle", "bold")

    def titleblock(self, sheet_no):
        self.rect(10, 10, 400, 277, sw=0.7)
        self.rect(12, 12, 396, 273, sw=0.2)
        y0 = 262
        self.rect(10, y0, 400, 25, sw=0.5)
        for xv in (125, 285, 345):
            self.line(xv, y0, xv, 287, 0.4)
        self.text(14, y0 + 6, "공사명", 2.4, c="#555")
        self.text(14, y0 + 14, "주차장형 지붕 태양광", 4.6, weight="bold")
        self.text(14, y0 + 21, "(Solar Carport) 계획 도면 · 지붕면적 10.0㎡", 3.0)
        self.text(129, y0 + 6, "도면명", 2.4, c="#555")
        self.text(129, y0 + 17, self.title, 7.5, weight="bold")
        self.text(289, y0 + 6, "축척", 2.4, c="#555")
        self.text(289, y0 + 15, self.scale, 4.0, weight="bold")
        self.text(289, y0 + 22, "단위: mm (표기 없는 한)", 2.4)
        self.text(349, y0 + 6, "도면번호", 2.4, c="#555")
        self.text(349, y0 + 17, f"{self.code}  ({sheet_no}/3)", 6.0, weight="bold")
        self.text(349, y0 + 23.5, "※ 기본(계획)설계도 · 시공 전 구조검토 필수", 2.0, c="#a00")

    def save(self, name, sheet_no):
        self.titleblock(sheet_no)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" '
               f'font-family="{FONT}">{self.defs}<rect width="420" height="297" fill="#fff"/>' + "".join(self.e) + "</svg>")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)


def table(sh, x, y, colw, rows, rh=6.0, head=True, size=2.7):
    tw = sum(colw)
    for i, r in enumerate(rows):
        yy = y + i * rh
        if i == 0 and head:
            sh.rect(x, yy, tw, rh, fill="#e8e8e8", sw=0.3)
        else:
            sh.rect(x, yy, tw, rh, sw=0.2)
        cx = x
        for j, cell in enumerate(r):
            if j:
                sh.line(cx, yy, cx, yy + rh, 0.2)
            sh.text(cx + 1.5, yy + rh * 0.68, cell, size, weight="bold" if (i == 0 and head) else "normal")
            cx += colw[j]


# ======================================================================
# 도면 1 : 평면도
# ======================================================================
def sheet_plan():
    sh = Sheet("A-01", "평  면  도", "1:25 / 1:100")
    sh.text(16, 24, "1. 지붕 평면도 (ROOF PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:25", 2.6, c="#555")
    ox, oy = 45, 72
    P = lambda x, y: (ox + x * S, oy + y * S)

    # 외곽
    x0, y0 = P(0, 0)
    sh.rect(x0, y0, L_ROOF * S, W_ROOF * S, sw=0.6)
    # 모듈 3매
    mx0 = (L_ROOF - (3 * MOD_W + 2 * MOD_GAP)) / 2
    my0 = (W_ROOF - MOD_L) / 2
    for i in range(3):
        x = mx0 + i * (MOD_W + MOD_GAP)
        px, py = P(x, my0)
        sh.rect(px, py, MOD_W * S, MOD_L * S, fill="#cfe0ee", stroke="#1f4e79", sw=0.35)
        for k in range(1, 6):  # 셀 라인
            sh.line(px + k * MOD_W * S / 6, py, px + k * MOD_W * S / 6, py + MOD_L * S, 0.08, c="#6b93b8")
        for k in range(1, 12):
            sh.line(px, py + k * MOD_L * S / 12, px + MOD_W * S, py + k * MOD_L * S / 12, 0.08, c="#6b93b8")
        sh.text(px + MOD_W * S / 2, py + MOD_L * S / 2 + 1.2, f"PV-{i+1}", 3.2, "middle", "bold", c="#1f4e79")
    # 도리(은선)
    for yy in PURLIN_Y:
        a, b = P(0, yy)
        sh.line(a, b, a + L_ROOF * S, b, 0.3, dash="2.4 1.2", c="#444")
    # 보(은선)
    for xx in COL_X:
        a, b = P(xx - 0.0375, 0)
        sh.rect(a, b, 0.075 * S, W_ROOF * S, sw=0.3, dash="2.4 1.2", stroke="#444")
    # 기둥
    for i, xx in enumerate(COL_X):
        a, b = P(xx - 0.1, COL_Y - 0.1)
        sh.rect(a, b, 0.2 * S, 0.2 * S, fill="url(#cut)", sw=0.6)
        sh.text(a + 0.1 * S, b - 1.6, f"C{i+1}", 3.0, "middle", "bold")
    # 치수 (상)
    sh.dimh(*[P(0, 0)[0], P(0.5, 0)[0]], P(0, 0)[1], -9, "500")
    sh.dimh(*[P(0.5, 0)[0], P(3.5, 0)[0]], P(0, 0)[1], -9, "3,000 (기둥 간격)")
    sh.dimh(*[P(3.5, 0)[0], P(4.0, 0)[0]], P(0, 0)[1], -9, "500")
    sh.dimh(P(0, 0)[0], P(4, 0)[0], P(0, 0)[1], -17, "4,000")
    # 치수 (좌)
    sh.dimv(P(0, 0)[1], P(0, COL_Y)[1], P(0, 0)[0], -9, "250", 2.4)
    sh.dimv(P(0, COL_Y)[1], P(0, 2.5)[1], P(0, 0)[0], -9, "2,250 (캔틸레버)")
    sh.dimv(P(0, 0)[1], P(0, 2.5)[1], P(0, 0)[0], -17, "2,500")
    # 치수 (우, 도리 간격)
    xr = P(4, 0)[0]
    sh.dimv(P(0, 0)[1], P(0, 0.68)[1], xr, 9, "680")
    sh.dimv(P(0, 0.68)[1], P(0, 1.82)[1], xr, 9, "1,140")
    sh.dimv(P(0, 1.82)[1], P(0, 2.5)[1], xr, 9, "680")
    # 절단선 A-A (x=0.5 기둥 중심), B-B (y=2.45)
    ax = P(0.5, 0)[0]
    sh.line(ax, P(0, -0.35)[1], ax, P(0, 2.9)[1], 0.5, dash="6 1.5 1 1.5")
    for yy, dy in ((P(0, -0.35)[1], 1), (P(0, 2.9)[1], -1)):
        sh.line(ax, yy, ax + 7, yy, 0.6, extra='marker-end="url(#arr)"')
    sh.text(ax - 2, P(0, -0.35)[1] - 1, "A", 4, "end", "bold")
    sh.text(ax - 2, P(0, 2.9)[1] + 4, "A", 4, "end", "bold")
    by = P(0, 2.45)[1]
    sh.line(P(-0.35, 0)[0], by, P(4.35, 0)[0], by, 0.5, dash="6 1.5 1 1.5")
    for xx in (P(-0.35, 0)[0], P(4.35, 0)[0]):
        sh.line(xx, by, xx, by - 7, 0.6, extra='marker-end="url(#arr)"')
    sh.text(P(-0.35, 0)[0] - 1.5, by + 1.5, "B", 4, "end", "bold")
    sh.text(P(4.35, 0)[0] + 1.5, by + 1.5, "B", 4, "start", "bold")
    # 방위·지붕 방향
    sh.north(ox + 195 - 20, 55)
    a, b = P(2.0, 1.4)
    sh.line(a, b - 7, a, b + 7, 0.5, extra='marker-end="url(#arr)"')
    sh.text(a + 2, b - 1, "10° 하향 (정남향)", 2.6)
    # 범례
    lx = 230
    ly = 218
    sh.text(lx, ly, "범 례", 3, weight="bold")
    sh.rect(lx, ly + 3, 8, 4, fill="#cfe0ee", stroke="#1f4e79")
    sh.text(lx + 10, ly + 6.2, "PV 모듈 (2,278×1,134)", 2.6)
    sh.line(lx, ly + 11, lx + 8, ly + 11, 0.3, dash="2.4 1.2")
    sh.text(lx + 10, ly + 11.8, "도리·보 (모듈 하부, 은선)", 2.6)
    sh.rect(lx, ly + 14, 8, 4, fill="url(#cut)")
    sh.text(lx + 10, ly + 17.2, "강관 기둥 (□-200×200×6)", 2.6)

    # ---- 개요 표 ----
    tx, ty = 16, 202
    sh.text(tx, ty - 3, "2. 설비 개요", 4.2, weight="bold")
    rows = [["항목", "내용", "비고"],
            ["지붕(수광) 면적", "4.0 m × 2.5 m = 10.0 ㎡", "모듈 3매 = 7.75 ㎡"],
            ["PV 모듈", "590 Wp급 × 3 EA (단결정)", "2,278×1,134×30 mm"],
            ["설치 용량", "약 1.77 kWp", "연 발전량 약 2,300 kWh 추정"],
            ["구조 형식", "편측 캔틸레버형 (기둥 2본)", "북측 기둥·남측 개방"],
            ["지붕 경사/방위", "10° / 정남향", "북고남저, 빗물 남측 배수"],
            ["최저 높이", "2,500 mm (보 하단 남측)", "주차장 유효높이 2.3 m 이상"]]
    table(sh, tx, ty, [34, 56, 50], rows, 6.0)

    # ---- 배치도 ----
    sx, sy = 245, 72
    sh.text(230, 24, "3. 주차장 배치도 (SITE PLAN)", 4.2, weight="bold")
    sh.text(230, 29, "SCALE 1:100", 2.6, c="#555")
    k = 10.0
    sh.rect(sx - 6, sy - 6, 5.0 * k + 60 + 12, 3 * 2.5 * k + 12, fill="#f3f3f3", stroke="#999", sw=0.2)
    for i in range(3):  # 주차면 3개 (동서 5.0 x 남북 2.5)
        covered = (i == 1)
        sh.rect(sx, sy + i * 2.5 * k, 5.0 * k, 2.5 * k, fill="#fff", sw=0.3)
        sh.text(sx + 2, sy + i * 2.5 * k + 5, "주차면 2.5×5.0" + (""), 2.2, c="#555")
    # 차량
    cx, cy = sx + 2 * 0, sy + 1 * 2.5 * k + 0.35 * k
    sh.rect(sx + 0.3 * k, cy + 0.0, 4.7 * k - 0.6 * k, 1.8 * k, fill="#e9e9e9", stroke="#666", sw=0.25, extra='rx="2"')
    sh.text(sx + 2.6 * k, cy + 1.0 * k + 3.5, "차량 4.7×1.8", 2.2, "middle", c="#555")
    # 지붕(동서 0.5 ~ 4.5)
    rx = sx + 0.5 * k
    ry = sy + 1 * 2.5 * k
    sh.rect(rx, ry, 4.0 * k, 2.5 * k, fill="#cfe0ee", stroke="#1f4e79", sw=0.5, extra='fill-opacity="0.55"')
    for xx in COL_X:
        sh.rect(rx + xx * k - 1, ry + COL_Y * k - 1, 2, 2, fill="#111")
    sh.text(rx + 2 * k, ry + 1.3 * k, "태양광 지붕", 2.6, "middle", "bold", c="#1f4e79")
    sh.text(sx + 5.0 * k + 6, sy + 3.75 * k, "통로 6.0 m →", 2.6, c="#555")
    sh.dimh(rx, rx + 4 * k, sy + 7.5 * k, 12, "지붕 4,000")
    sh.dimv(ry, ry + 2.5 * k, sx, -8, "2,500")
    sh.north(sx + 5.0 * k + 40, sy + 8)
    sh.text(230, 176, "※ 주차면 1대(2.5×5.0=12.5㎡) 중 4.0×2.5(10㎡)를 덮는 계획.", 2.6)
    sh.text(230, 181, "   차량 전체를 덮으려면 지붕 길이를 5.0 m로 확장(12.5㎡, 모듈 4매).", 2.6)
    sh.text(230, 186, "※ 기둥은 주차면 북측 여유폭(차량 문 열림 영역 밖)에 배치.", 2.6)
    sh.text(230, 191, "※ 기둥 전면에 차량 충돌 방호용 휠스토퍼·볼라드 설치 권장.", 2.6)
    sh.text(230, 196, "※ 주차장법 시행규칙: 주차장 내 유효높이 2.3 m 이상 확보.", 2.6)
    sh.save("A-01_평면도.svg", 1)


# ======================================================================
# 도면 2 : 단면도
# ======================================================================
def poche(sh, pts):
    sh.poly(pts, fill="#2b2b2b", stroke="#111", sw=0.3)


def sheet_section():
    sh = Sheet("A-02", "단  면  도", "1:25")
    sh.text(16, 24, "1. A-A 단면도 (캔틸레버 직각 방향)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:25", 2.6, c="#555")
    oxA, oyA = 50, 200
    sx = lambda y: oxA + y * S
    sz = lambda z: oyA - z * S

    # 지반 / 기초
    sh.rect(sx(-0.9), sz(0), 3.9 * S, 1.25 * S, fill="url(#soil)", stroke="none", sw=0)
    sh.line(sx(-0.9), sz(0), sx(3.0), sz(0), 0.7)
    sh.text(sx(2.85), sz(0) + 3.5, "GL ±0", 2.8, "end")
    fx0, fx1 = COL_Y - 0.6, COL_Y + 0.6
    sh.rect(sx(fx0 - 0.1), sz(-1.15), 1.4 * S, 0.1 * S, fill="#fff", sw=0.3)  # 버림콘크리트
    sh.rect(sx(fx0), sz(0.15), 1.2 * S, 1.2 * S, fill="url(#conc)", sw=0.5)
    # 철근 (개략)
    sh.line(sx(fx0 + 0.07), sz(-0.95), sx(fx1 - 0.07), sz(-0.95), 0.5, c="#a33")
    sh.line(sx(fx0 + 0.07), sz(-0.95), sx(fx0 + 0.07), sz(0.07), 0.5, c="#a33")
    sh.line(sx(fx1 - 0.07), sz(-0.95), sx(fx1 - 0.07), sz(0.07), 0.5, c="#a33")
    # 앵커볼트(은선)
    for dy in (-0.135, 0.135):
        sh.line(sx(COL_Y + dy), sz(0.2), sx(COL_Y + dy), sz(-0.5), 0.5, dash="2 1", c="#333")
    # 베이스 플레이트 + 기둥
    sh.rect(sx(COL_Y - 0.175), sz(0.172), 0.35 * S, 0.022 * S, fill="#2b2b2b", sw=0.3)
    zc = beam_under(COL_Y - 0.1) + 0.03
    poche(sh, [(sx(COL_Y - 0.1), sz(0.172)), (sx(COL_Y + 0.1), sz(0.172)),
               (sx(COL_Y + 0.1), sz(zc)), (sx(COL_Y - 0.1), sz(zc))])
    # 지붕 (회전 그룹)
    tz = beam_top(0)
    L = W_ROOF / COS
    g = [f'<g transform="translate({sx(0):.2f},{sz(tz):.2f}) rotate(10)">']
    g.append(f'<rect x="0" y="0" width="{L*S:.2f}" height="{BEAM_H*S:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.3"/>')
    for yy in PURLIN_Y:
        u = yy / COS
        g.append(f'<rect x="{(u-0.025)*S:.2f}" y="{-PUR_H*S:.2f}" width="{0.05*S:.2f}" height="{PUR_H*S:.2f}" fill="#2b2b2b" stroke="#111" stroke-width="0.25"/>')
    mu0 = ((W_ROOF - MOD_L) / 2) / COS
    g.append(f'<rect x="{mu0*S:.2f}" y="{-(PUR_H+MOD_T)*S:.2f}" width="{(MOD_L/COS)*S:.2f}" height="{MOD_T*S:.2f}" fill="#1f4e79" stroke="#0d2740" stroke-width="0.25"/>')
    g.append("</g>")
    sh.add("".join(g))

    # 치수 : 우측 높이
    xr = sx(W_ROOF)
    sh.dimv(sz(0), sz(TIP_UNDER), xr, 14, "최저높이 2,500")
    ztop = beam_top(0.111) + (PUR_H + MOD_T) / COS
    sh.dimv(sz(0), sz(ztop), xr, 24, f"최고높이 약 {round(ztop*1000/10)*10:,}")
    # 좌측 기둥 높이/기초
    sh.dimv(sz(0), sz(beam_under(COL_Y)), sx(fx0), -14, f"기둥 높이 약 {round(beam_under(COL_Y)*1000/10)*10:,}")
    sh.dimv(sz(0.15), sz(-1.05), sx(fx0 - 0.1), -22, "기초 H=1,200")
    # 상부 가로 치수
    yt = sz(ztop) - 10
    sh.dimh(sx(0), sx(COL_Y), sz(ztop) - 1, -9, "250", 2.4)
    sh.dimh(sx(COL_Y), sx(W_ROOF), sz(ztop) - 1, -9, "2,250 (캔틸레버)")
    sh.dimh(sx(0), sx(W_ROOF), sz(ztop) - 1, -17, "2,500 (수평투영)")
    sh.dimh(sx(fx0), sx(fx1), sz(-1.15), 12, "기초 1,200")
    # 각도
    sh.text(sx(1.6), sz(beam_under(1.6)) + 7, "경사 10°", 3.0, "middle", "bold")
    # 지시선
    sh.leader(sx(2.2), sz(beam_top(2.2) + 0.08) - 0.3, sx(3.3), sz(3.25), "PV 모듈 590Wp")
    sh.leader(sx(1.82), sz(beam_top(1.82) + 0.04), sx(3.3), sz(3.05), "P1 도리 C-100×50")
    sh.leader(sx(1.4), sz(beam_top(1.4) - 0.07), sx(3.3), sz(2.85), "B1 보 H-150×75")
    sh.leader(sx(COL_Y + 0.1), sz(1.8), sx(1.0), sz(1.6), "C1 강관 □-200×200×6")
    sh.leader(sx(COL_Y + 0.175), sz(0.18), sx(1.0), sz(0.8), "BP1 PL-350×350×22, 앵커 4-M20")
    sh.leader(sx(fx1 - 0.05), sz(-0.5), sx(1.5), sz(-0.5), "F1 독립기초 1,200×1,200")
    sh.text(sx(2.0), sz(-0.95), "지반 (지내력 확인 필요)", 2.4)
    sh.text(sx(-0.6), sz(3.6), "북 N", 3.5, "middle", "bold")
    sh.text(sx(2.6), sz(2.0), "남 S", 3.5, "middle", "bold")

    # ---------------- B-B ----------------
    sh.text(225, 24, "2. B-B 단면도 (기둥 열 방향, 남측에서 북향)", 4.2, weight="bold")
    sh.text(225, 29, "SCALE 1:25", 2.6, c="#555")
    oxB, oyB = 228, 200
    bx = lambda x: oxB + x * S
    bz = lambda z: oyB - z * S
    sh.rect(bx(-0.6), bz(0), 5.2 * S, 1.25 * S, fill="url(#soil)", stroke="none", sw=0)
    sh.line(bx(-0.6), bz(0), bx(4.6), bz(0), 0.7)
    # 모듈 하부면 밴드 (북쪽으로 올라가는 지붕 하부)
    zl = beam_top(2.389) + PUR_H / COS
    zh = beam_top(0.111) + (PUR_H + MOD_T) / COS
    mx0 = (L_ROOF - (3 * MOD_W + 2 * MOD_GAP)) / 2
    for i in range(3):
        x = mx0 + i * (MOD_W + MOD_GAP)
        sh.rect(bx(x), bz(zh), MOD_W * S, (zh - zl) * S, fill="#cfe0ee", stroke="#1f4e79", sw=0.3)
        sh.text(bx(x + MOD_W / 2), bz(zl) - 4, f"PV-{i+1}", 3, "middle", "bold", c="#1f4e79")
    # 도리 (보이는 2열)
    for yy in PURLIN_Y:
        z0 = beam_top(yy)
        sh.rect(bx(0), bz(z0 + PUR_H / COS), L_ROOF * S, PUR_H / COS * S, fill="#9aa0a6", stroke="#333", sw=0.3)
    # 기둥 (배후, 비절단) + 기초(은선)
    for xx in COL_X:
        sh.rect(bx(xx - 0.1), bz(beam_under(COL_Y)), 0.2 * S, beam_under(COL_Y) * S, fill="#d9d9d9", stroke="#111", sw=0.4)
        sh.rect(bx(xx - 0.6), bz(0.15), 1.2 * S, 1.2 * S, sw=0.35, dash="2.4 1.2", stroke="#444")
        # 절단된 보(H 단면) y=2.45
        zt = beam_top(2.45)
        poche(sh, [(bx(xx - 0.0375), bz(zt)), (bx(xx + 0.0375), bz(zt)),
                   (bx(xx + 0.0375), bz(zt - BEAM_H / COS)), (bx(xx - 0.0375), bz(zt - BEAM_H / COS))])
    # 치수
    yb = bz(zh) - 7
    sh.dimh(bx(0), bx(0.5), bz(zh), -6, "500")
    sh.dimh(bx(0.5), bx(3.5), bz(zh), -6, "3,000 (기둥 간격)")
    sh.dimh(bx(3.5), bx(4.0), bz(zh), -6, "500")
    sh.dimh(bx(0), bx(4.0), bz(zh), -14, "4,000")
    sh.dimv(bz(0), bz(TIP_UNDER), bx(4.0), 9, "최저 2,500")
    sh.dimv(bz(0), bz(beam_under(COL_Y)), bx(4.0), 17, f"기둥 약 {round(beam_under(COL_Y)*1000/10)*10:,}")
    sh.leader(bx(0.5), bz(1.2), bx(1.0), bz(1.6), "C1")
    sh.leader(bx(3.5), bz(1.2), bx(3.0), bz(1.6), "C2", anchor="end")
    sh.leader(bx(0.5), bz(zt), bx(1.0), bz(2.2), "B1 (절단)")
    sh.leader(bx(2.0), bz(beam_top(1.82) + 0.05), bx(1.4), bz(2.0), "P1 도리 (2열)")
    sh.leader(bx(0.9), bz(-0.5), bx(1.3), bz(-0.78), "F1 (지중)")
    sh.text(bx(2.0), bz(-0.95), "※ 기초는 은선(GL 아래 지중부 생략 표기)", 2.4, "middle", c="#555")
    sh.save("A-02_단면도.svg", 2)


# ======================================================================
# 도면 3 : 구조도
# ======================================================================
def sheet_struct():
    sh = Sheet("S-01", "구  조  도", "1:25 / 1:5")
    sh.text(16, 24, "1. 지붕 골조 평면도 (FRAMING PLAN)", 4.2, weight="bold")
    sh.text(16, 29, "SCALE 1:25", 2.6, c="#555")
    ox, oy = 45, 48
    P = lambda x, y: (ox + x * S, oy + y * S)
    a, b = P(0, 0)
    sh.rect(a, b, L_ROOF * S, W_ROOF * S, sw=0.3, dash="1 1", stroke="#888")
    # 도리
    for i, yy in enumerate(PURLIN_Y):
        p1 = P(0, yy)
        sh.rect(p1[0], p1[1] - 0.025 * S, L_ROOF * S, 0.05 * S, fill="#9aa0a6", sw=0.4)
    # X 가새 (보 사이 패널)
    p0, p1 = P(0.5, PURLIN_Y[0]), P(3.5, PURLIN_Y[1])
    sh.line(p0[0], p0[1], p1[0], p1[1], 0.35, c="#a33")
    sh.line(p0[0], p1[1], p1[0], p0[1], 0.35, c="#a33")
    sh.text((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 6, "BR1  Φ12 X가새 (턴버클)", 2.6, "middle", c="#a33")
    # 보
    for xx in COL_X:
        a2, b2 = P(xx - 0.0375, 0)
        sh.rect(a2, b2, 0.075 * S, W_ROOF * S, fill="#555", sw=0.4)
    # 기둥
    for i, xx in enumerate(COL_X):
        a2, b2 = P(xx - 0.1, COL_Y - 0.1)
        sh.rect(a2, b2, 0.2 * S, 0.2 * S, fill="url(#cut)", sw=0.7)
        sh.text(a2 + 0.1 * S, b2 - 1.6, f"C{i+1}", 3.0, "middle", "bold")
    sh.text(P(0.5, 0)[0] - 3, P(0, 1.3)[1], "B1", 3.0, "end", "bold")
    sh.text(P(3.5, 0)[0] + 3, P(0, 1.3)[1], "B1", 3.0, "start", "bold")
    sh.text(P(2.0, 0)[0], P(0, 0.68)[1] - 2.5, "P1", 3.0, "middle", "bold")
    sh.text(P(2.0, 0)[0], P(0, 1.82)[1] - 2.5, "P1", 3.0, "middle", "bold")
    sh.dimh(P(0, 0)[0], P(4, 0)[0], P(0, 0)[1], -16, "4,000")
    sh.dimh(P(0.5, 0)[0], P(3.5, 0)[0], P(0, 0)[1], -9, "3,000")
    sh.dimv(P(0, 0)[1], P(0, 2.5)[1], P(0, 0)[0], -9, "2,500")
    xr = P(4, 0)[0]
    sh.dimv(P(0, 0)[1], P(0, 0.68)[1], xr, 8, "680")
    sh.dimv(P(0, 0.68)[1], P(0, 1.82)[1], xr, 8, "1,140")
    sh.dimv(P(0, 1.82)[1], P(0, 2.5)[1], xr, 8, "680")
    sh.north(222, 140)

    # ---- 기초 상세 ----
    sh.text(16, 160, "2. 기초 단면 상세 (F1)", 4.2, weight="bold")
    sh.text(16, 165, "SCALE 1:25", 2.6, c="#555")
    fx, fz0 = 70, 205  # 기초 중심 x, GL y
    fz = lambda z: fz0 - z * S
    fxx = lambda y: fx + y * S
    sh.rect(fxx(-1.0), fz(0), 2.0 * S, 1.3 * S, fill="url(#soil)", stroke="none", sw=0)
    sh.line(fxx(-1.0), fz(0), fxx(1.0), fz(0), 0.7)
    sh.text(fxx(1.0), fz(0) - 1.5, "GL ±0", 2.6, "end")
    sh.rect(fxx(-0.7), fz(-1.15), 1.4 * S, 0.1 * S, fill="#fff", sw=0.3)
    sh.rect(fxx(-0.6), fz(0.15), 1.2 * S, 1.2 * S, fill="url(#conc)", sw=0.5)
    sh.line(fxx(-0.53), fz(-0.95), fxx(0.53), fz(-0.95), 0.6, c="#a33")
    sh.line(fxx(-0.53), fz(-0.95), fxx(-0.53), fz(0.07), 0.6, c="#a33")
    sh.line(fxx(0.53), fz(-0.95), fxx(0.53), fz(0.07), 0.6, c="#a33")
    for xs in (-0.135, 0.135):
        sh.line(fxx(xs), fz(0.2), fxx(xs), fz(-0.5), 0.55, dash="2 1", c="#333")
        sh.rect(fxx(xs) - 0.8, fz(0.2) - 0.6, 1.6, 0.6 + 0.0, fill="#111", sw=0.1)
    sh.rect(fxx(-0.175), fz(0.172), 0.35 * S, 0.022 * S, fill="#2b2b2b", sw=0.3)
    sh.rect(fxx(-0.1), fz(0.75), 0.2 * S, (0.75 - 0.172) * S, fill="#2b2b2b", sw=0.3)
    sh.line(fxx(-0.1), fz(0.75), fxx(0.1), fz(0.75) , 0.3)
    sh.line(fxx(-0.1) - 1.5, fz(0.78) , fxx(0.1) + 1.5, fz(0.78), 0.3, dash="1 1")
    sh.text(fxx(0), fz(0.78) - 1.2, "↑ 기둥 C1 (□-200×200×6)", 2.4, "middle")
    sh.text(fxx(0), fz(-1.15) + 6, "1,200 × 1,200 (평면)", 2.6, "middle")
    sh.dimv(fz(0.15), fz(-1.05), fxx(-0.6), -9, "1,200")
    sh.dimv(fz(0.15), fz(0), fxx(0.6), 7, "150", 2.2)
    sh.leader(fxx(0.53), fz(-0.95) + 0, fxx(1.45), fz(-1.0), "하부 철근 D13@200 양방향")
    sh.leader(fxx(0.135), fz(-0.45), fxx(1.45), fz(-0.45), "앵커볼트 M20, L=500")
    sh.leader(fxx(0.0), fz(0.183), fxx(1.45), fz(0.42), "PL-350×350×22 + 그라우트")
    sh.leader(fxx(0.3), fz(-1.1), fxx(1.45), fz(-1.25) , "버림콘크리트 t=100")

    # ---- 베이스 플레이트 평면 ----
    cx, cy = 225, 212
    sh.text(150, 160, "3. 베이스 플레이트 평면 (BP1)", 4.2, weight="bold")
    sh.text(150, 165, "SCALE 1:5  (확대)", 2.6, c="#555")
    k = 200.0  # 1:5
    sh.rect(cx - 0.175 * k / 1000 * 1000 / 5 * 0 - 35, cy - 35, 70, 70, fill="#f4f4f4", stroke="#111", sw=0.5)
    sh.rect(cx - 20, cy - 20, 40, 40, fill="url(#cut)", sw=0.7)
    for dx in (-27, 27):
        for dy in (-27, 27):
            sh.circ(cx + dx, cy + dy, 3.0, fill="#fff", sw=0.5)
            sh.circ(cx + dx, cy + dy, 1.4, fill="#111", sw=0.1)
    sh.dimh(cx - 35, cx + 35, cy + 35, 8, "350")
    sh.dimh(cx - 27, cx + 27, cy - 35, -8, "270 (볼트 간격)")
    sh.dimv(cy - 20, cy + 20, cx - 35, -8, "200")
    sh.text(cx + 42, cy, "4-M20 앵커볼트", 2.6)
    sh.text(cx + 42, cy + 5, "리브 PL-9 (4방향)", 2.6)

    # ---- 부재표 ----
    sh.text(235, 24, "4. 부재 리스트", 4.2, weight="bold")
    rows = [["부호", "부재", "규격", "수량", "재질"],
            ["C1·C2", "기둥", "□-200×200×6", "2", "SS275 HDG"],
            ["B1", "캔틸레버 보", "H-150×75×5×7  L=2,540", "2", "SS275 HDG"],
            ["P1", "도리", "C-100×50×20×2.3  L=4,000", "2", "SGC400 도금"],
            ["BR1", "X 가새", "Φ12 라운드바+턴버클", "2조", "SS275 HDG"],
            ["BP1", "베이스 플레이트", "PL-350×350×22", "2", "SS275 HDG"],
            ["AB", "앵커볼트", "M20, L=500", "8", "SS275/8.8"],
            ["F1", "독립기초", "1,200×1,200×1,200", "2", "fck24 / SD400"],
            ["PV", "태양광 모듈", "590Wp 2,278×1,134", "3", "—"]]
    table(sh, 235, 28, [17, 30, 55, 12, 25], rows, 6.0, size=2.5)

    # ---- 설계 가정/주의 ----
    ny = 96
    sh.text(235, ny, "5. 구조 개요 및 가정 (계획 단계 추정값)", 4.2, weight="bold")
    notes = [
        "① 구조형식: 편측 캔틸레버형 (기둥 2본, 보 외팔 L=2.25 m) - 지붕 4.0×2.5 m",
        "② 고정하중(모듈+골조) 약 0.30 kN/㎡, 적설 0.5 kN/㎡ 가정 (지역 확인)",
        "③ 풍하중: 개방형 지붕 + 10° 경사 → 상향(uplift) 지배 가능, 기초 인발 검토",
        "④ 개략 검토: 보 모멘트 M≈8 kN·m, 기초 전도모멘트 M≈15 kN·m 수준",
        "⑤ 독립기초 1.2×1.2×1.2 m는 가정치. 지내력·동결심도·풍속 확정 후 변경",
        "⑥ 용접부 도금 후 보수, 모듈은 알루미늄 클램프(엔드/미드)로 고정",
        "⑦ 접지: 기둥 C1·C2 접지(접지극 연결), 모듈 프레임 등전위 본딩",
        "⑧ 본 도면은 계획 도면입니다. 구조기술사의 구조계산 및 인허가",
        "    (건축/개발행위 신고, 전기사업·공사계획 등) 후 시공도면으로 확정하십시오.",
    ]
    for i, n in enumerate(notes):
        sh.text(235, ny + 7 + i * 5.2, n, 2.5)
    sh.save("S-01_구조도.svg", 3)


if __name__ == "__main__":
    sheet_plan()
    sheet_section()
    sheet_struct()
    print("done", OUT)
