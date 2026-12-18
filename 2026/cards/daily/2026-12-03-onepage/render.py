#!/usr/bin/env python3
"""오늘의 시장 노트 한 장(1080x1440) — 시황 전 칸 + 초보 한 줄 풀이. python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" → '확인 중') ──
DATE = "2026년 12월 3일 목요일"
KR = {"t": "🇰🇷 국내 주요지표", "asof": "12.3 마감", "rows": [
    ("코스피", "5,518.27", "+3.17%"),
    ("원·달러", "1,321.3원", "−4.9원"),
], "sub": "6거래일 연속 상승 · 외국인 7,471억·기관 7,313억 순매수",
   "tip": "환율이 내리면 ==원화 힘이 세진 것==. 해외여행은 싸지고 달러 자산은 원화로 줄어요."}
US = {"t": "🇺🇸 간밤의 미국 증시", "asof": "12.2 현지 마감", "rows": [
    ("나스닥", "24,689.01", "−0.45%"),
    ("S&P500", "7,401.26", "−0.04%"),
    ("다우존스", "51,257.32", "+0.63%"),
], "sub": "",
   "tip": "나스닥=기술주, 다우=전통 대기업. ==둘이 엇갈리면== 돈이 업종을 옮겨 탄 날."}
ISSUES = [  # (제목, 설명)
    ("반도체 수출 규제 불확실성", "젠슨 황 엔비디아 CEO 의회 청문회를 앞두고 대중국 규제 우려 → AI·반도체주 약세"),
    ("미 국채금리·유가 동반 상승", "미 10년물 5.075%(2주 만의 최고) · 브렌트유 95.43달러 · 중동 긴장"),
    ("기술주 약세, 방어주 강세", "헬스케어·금융주가 버티며 다우는 상승 · S&P500은 보합권"),
]
CHIPS = {"t": "🔻 반도체 하락", "asof": "12.2 현지", "rows": [
    ("필라델피아 반도체지수", "9,626.80", "−2.59%"),
    ("엔비디아", "151.72달러", "−3.00%"),
    ("마이크론", "719.51달러", "−1.65%"),
    ("인텔", "", "−3.26%"),
    ("AMD", "", "−1.28%"),
    ("브로드컴", "", "−0.44%"),
], "tip": "한국 증시는 ==반도체 비중이 커서== 이 칸이 다음 날 코스피에 자주 번져요."}
ETF = {"t": "📊 ETF로 보는 차이", "asof": "12.2 현지", "rows": [
    ("S&P500 따라가는 ETF", "지수와 거의 같이", "≈ −0.04%"),
    ("반도체지수", "기초 지수", "−2.59%"),
    ("SOXL (반도체 3배)", "42.10달러", "−7.82%"),
], "tip": "==3배 ETF는 손실도 약 3배==. 매일 다시 맞춰져 오래 들면 ‘3배’가 안 맞을 수 있어요."}
KRN = {"t": "🌙 간밤 한국 관련 지표", "asof": "", "rows": [
    ("코스피200 야간선물", "", ""),
    ("SK하이닉스 미국 예탁증서", "131.38달러", "−1.94%"),
], "tip": "야간선물은 ==밤사이 매겨진 코스피200 가격표==. 다음 날 아침 분위기를 미리 보는 창이에요."}
TERMS = [  # 오늘 꼭 알 말 (말, 풀이)
    ("미국 10년물 국채금리", "전 세계 돈의 ‘기본 이자’. 오르면 대출 금리와 주식 몸값 기준이 같이 올라요."),
    ("순매수", "산 돈 − 판 돈. 큰돈이 어느 쪽으로 갔는지 보여 줘요."),
    ("방어주", "경기가 나빠도 덜 흔들리는 업종(헬스케어·생필품 등)."),
]
SRC = "출처: 아시아경제·파이낸셜뉴스·글로벌이코노믹(국내 12.3) · 뉴스핌·서울신문·파이낸셜뉴스·센머니(뉴욕 12.2 마감). ‘확인 중’은 수치 확인 전이라 비운 칸."
NOTE = "공부용 일반 정보이며 특정 종목·ETF의 매수·매도 권유가 아닙니다. 과거 수치는 미래 결과를 보장하지 않습니다."
# ────────────────────────────────────────────────────────

import html, re
FONT = (Path(__file__).resolve().parents[4] / "tools/fonts").as_uri()
W, H = 1080, 1440


def fmt(s):
    s = html.escape(s)
    return re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s, flags=re.S).replace("\n", "<br>")


def chg(v):
    c = "up" if v.startswith("+") else "dn" if v.startswith(("−", "-", "≈ −")) else ""
    return f'<span class="chg {c}">{html.escape(v) or "—"}</span>'


CSS = f"""
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Regular.otf);font-weight:400}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Bold.otf);font-weight:700}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Black.otf);font-weight:900}}
:root{{--yel:#F7C948;--ink:#1C1A15;--muted:#7C7362;--soft:#4A4436;--cream:#FFF8E1;--up:#D2412F;--dn:#2F5BD2;--line:#E9E1C8}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#888;font-family:NK,'Noto Color Emoji';color:var(--ink);word-break:keep-all}}
.card{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:var(--yel);padding:36px 36px 0}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end}}
.pill{{background:var(--ink);color:var(--yel);padding:6px 14px;border-radius:30px;font-size:17px;font-weight:700;letter-spacing:.06em}}
.hd h1{{font-size:46px;font-weight:900;letter-spacing:-.045em;margin-top:10px;line-height:1.1}}
.hd .sub{{font-size:19px;font-weight:700;color:#5C4A12;text-align:right;line-height:1.35}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px}}
.p{{background:#fff;border-radius:20px;padding:16px 20px 14px;box-shadow:0 5px 0 rgba(28,26,21,.12);display:flex;flex-direction:column}}
.lab{{display:flex;justify-content:space-between;align-items:center;font-size:21px;font-weight:900;margin-bottom:2px}}
.lab span{{font-size:14px;font-weight:700;color:var(--muted)}}
.row{{display:flex;align-items:baseline;gap:10px;border-bottom:1.5px dashed var(--line);padding:5px 0}}
.row .n{{font-size:17px;font-weight:700;color:var(--soft);flex:1}}
.row .v{{font-size:23px;font-weight:900;letter-spacing:-.02em}}
.row .v.na{{font-size:15px;color:#B3AA92;font-weight:700}}
.big .row .v{{font-size:30px}}
.chg{{font-size:18px;font-weight:900;min-width:78px;text-align:right}}.up{{color:var(--up)}}.dn{{color:var(--dn)}}
.s{{font-size:14px;color:var(--muted);font-weight:700;margin-top:6px}}
.tip{{margin-top:auto;padding-top:6px}}
.tip div{{background:var(--cream);border-radius:12px;padding:8px 12px;font-size:16px;line-height:1.45;font-weight:700}}
.tip b{{background:var(--ink);color:var(--yel);font-size:12px;padding:2px 7px;border-radius:20px;margin-right:6px;vertical-align:2px}}
.iss{{margin-top:10px}}
.iss .it{{display:grid;grid-template-columns:34px 1fr;gap:0 10px;padding:5px 0;border-bottom:1.5px dashed var(--line)}}
.iss .it:last-child{{border:none}}
.no{{grid-row:span 2;width:28px;height:28px;border-radius:50%;background:var(--ink);color:var(--yel);font-size:15px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-top:2px}}
.iss .tt{{font-size:20px;font-weight:900}}
.iss .ln{{font-size:16px;color:var(--soft)}}
.terms{{background:var(--ink);color:#fff;box-shadow:none}}
.terms .lab{{color:var(--yel)}}
.terms .tr{{padding:4px 0;border-bottom:1px solid rgba(255,255,255,.15)}}
.terms .tr:last-child{{border:none}}
.terms .w{{font-size:18px;font-weight:900;color:var(--yel)}}
.terms .d{{font-size:15px;line-height:1.45;color:rgba(255,255,255,.85)}}
.foot{{position:absolute;left:36px;right:36px;bottom:18px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px;font-size:12.5px;line-height:1.45;color:#5C4A12}}
.foot .brand{{font-weight:900;font-size:19px;flex:none;color:var(--ink)}}
"""


def rows(d):
    out = ""
    for n, v, c in d["rows"]:
        vv = f'<span class="v">{html.escape(v)}</span>' if v else '<span class="v na">확인 중</span>'
        out += f'<div class="row"><span class="n">{html.escape(n)}</span>{vv}{chg(c) if c or v else ""}</div>'
    return out


def panel(d, cls=""):
    asof = f'<span>{html.escape(d["asof"])}</span>' if d.get("asof") else ""
    sub = f'<div class="s">{html.escape(d["sub"])}</div>' if d.get("sub") else ""
    return (f'<div class="p {cls}"><div class="lab">{d["t"]}{asof}</div>{rows(d)}{sub}'
            f'<div class="tip"><div><b>초보 한 줄</b>{fmt(d["tip"])}</div></div></div>')


def page():
    iss = "".join(f'<div class="it"><span class="no">{i+1}</span><span class="tt">{html.escape(t)}</span><span class="ln">{html.escape(l)}</span></div>'
                  for i, (t, l) in enumerate(ISSUES))
    terms = "".join(f'<div class="tr"><div class="w">{html.escape(w)}</div><div class="d">{html.escape(d)}</div></div>' for w, d in TERMS)
    return (f'<section class="card" id="c1"><div class="hd"><div><span class="pill">오늘의 시장 노트</span><h1>{html.escape(DATE)}</h1></div>'
            f'<div class="sub">숫자 + 초보 한 줄<br>키움멘토 시장 공부</div></div>'
            f'<div class="g2">{panel(KR, "big")}{panel(US, "big")}</div>'
            f'<div class="p iss"><div class="lab">💡 오늘의 핵심 이슈<span>시장을 움직인 이유</span></div>{iss}</div>'
            f'<div class="g2">{panel(CHIPS)}{panel(ETF)}</div>'
            f'<div class="g2">{panel(KRN)}<div class="p terms"><div class="lab">📒 오늘 꼭 알 말 3</div>{terms}</div></div>'
            f'<div class="foot"><span>{html.escape(SRC)}<br>{html.escape(NOTE)}</span><span class="brand">키움멘토 · 재무설계</span></div></section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    src = out / "_page.html"
    src.write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{page()}</body></html>', encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        gap = pg.evaluate("(()=>{const f=document.querySelector('.foot').getBoundingClientRect().top;const l=[...document.querySelectorAll('.g2')].pop().getBoundingClientRect().bottom;return f-l})()")
        print("gap above footer px:", round(gap))
        pg.locator("#c1").screenshot(path=str(out / "note.png"))
        b.close()
    src.unlink()
    print("ok", out)


if __name__ == "__main__":
    main()
