#!/usr/bin/env python3
"""오늘의 시장 노트 — 투자 초보용 시황 1장(1080x1350, 노란 톤). python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" 로 비움) ──
DATE = "2026년 12월 3일 목요일"
KR = {"asof": "12.3 마감", "rows": [  # (이름, 값, 등락)
    ("코스피", "5,518.27", "+3.17%"),
    ("코스닥", "756.13", "+3.27%"),
    ("원·달러", "1,321.3원", "−4.9원"),
], "who": "외국인 +7,471억 · 기관 +7,313억 · 개인 −2조 4,040억",
   "read": "==누가 샀나==를 보면 오른 이유가 보여요. 오늘은 외국인·기관이 사고 개인이 팔았습니다."}
US = {"asof": "12.2 현지 마감", "rows": [
    ("다우", "51,257.32", "+0.63%"),
    ("S&P500", "7,401.26", "−0.04%"),
    ("나스닥", "24,689.01", "−0.45%"),
], "who": "미 10년물 국채금리 5.076% (상승)",
   "read": "나스닥↓ 다우↑ 는 ==기술주에서 전통 업종으로== 돈이 옮겨 간 날이라는 신호예요."}
ISSUES = [  # (제목, 내 돈과의 연결)
    ("중동 긴장 → 유가·금리 동반 상승", "기름값, 그리고 대출 금리 기준에 영향을 줄 수 있어요."),
    ("미국 반도체주 약세 · 대중국 수출 규제 우려", "반도체 비중이 큰 한국 증시에 자주 번지는 뉴스예요."),
    ("11월 수출 1,216억 달러 · 월 기준 역대 최대", "달러가 많이 들어오면 환율이 내려가는 쪽으로 작용해요."),
]
TWIST = {"t": "오늘의 반전", "big": "간밤 미국 반도체는 약세,\n그런데 코스피는 ==+3.17%==",
         "body": "하루 뉴스로 내일 시장을 맞히기는 어렵습니다.\n숫자 옆에 '왜'를 한 줄 적는 습관이 먼저예요."}
TERM = {"t": "오늘의 용어", "word": "미국 10년물 국채금리",
        "body": "전 세계 돈의 '기본 이자'라고 보면 쉬워요. 이게 오르면 대출 금리와 주식의 몸값을 재는 기준도 같이 올라갑니다."}
SRC = "출처: 아시아경제(12.3 16:07) · 파이낸셜뉴스(12.3) · 글로벌이코노믹(12.3, 환율 15:30 기준) · 센머니(12.3, 뉴욕 12.2 마감)"
NOTE = "공부용 일반 정보이며 특정 종목·상품의 매수·매도 권유가 아닙니다. 과거 수치는 미래 결과를 보장하지 않습니다."
# ────────────────────────────────────────────────────────

import html, re
FONT = (Path(__file__).resolve().parents[4] / "tools/fonts").as_uri()


def fmt(s):
    s = html.escape(s)
    s = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s, flags=re.S)
    return s.replace("\n", "<br>")


def chg(v):
    c = "up" if v.startswith("+") else "dn" if v.startswith(("−", "-")) else ""
    return f'<span class="chg {c}">{html.escape(v)}</span>'


CSS = f"""
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Regular.otf);font-weight:400}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Bold.otf);font-weight:700}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Black.otf);font-weight:900}}
:root{{--yel:#F7C948;--ink:#1C1A15;--muted:#7C7362;--soft:#4A4436;--cream:#FFF8E1;--up:#D2412F;--dn:#2F5BD2}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#888;font-family:NK,'Noto Color Emoji';color:var(--ink);word-break:keep-all}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--yel);padding:44px 44px 0}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end}}
.hd .pill{{background:var(--ink);color:var(--yel);padding:7px 16px;border-radius:30px;font-size:19px;font-weight:700;letter-spacing:.06em}}
.hd h1{{font-size:58px;font-weight:900;letter-spacing:-.045em;margin-top:12px;line-height:1.1}}
.hd .sub{{font-size:21px;font-weight:700;color:#5C4A12;text-align:right;line-height:1.4}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:24px}}
.p{{background:#fff;border-radius:24px;padding:22px 24px;box-shadow:0 6px 0 rgba(28,26,21,.12)}}
.p .lab{{display:flex;justify-content:space-between;align-items:center;font-size:23px;font-weight:900}}
.p .lab span{{font-size:16px;font-weight:700;color:var(--muted)}}
.row{{display:flex;align-items:baseline;justify-content:space-between;border-bottom:1.5px dashed #E6DFC9;padding:10px 0}}
.row .n{{font-size:20px;font-weight:700;color:var(--soft);width:92px}}
.row .v{{font-size:34px;font-weight:900;letter-spacing:-.03em;flex:1}}
.chg{{font-size:23px;font-weight:900}}.up{{color:var(--up)}}.dn{{color:var(--dn)}}
.who{{font-size:17px;color:var(--muted);margin-top:10px;font-weight:700}}
.read{{margin-top:10px;background:var(--cream);border-radius:14px;padding:12px 14px;font-size:19px;line-height:1.5;font-weight:700}}
.read b{{background:var(--ink);color:var(--yel);font-size:14px;padding:2px 8px;border-radius:20px;margin-right:8px;vertical-align:2px}}
.iss{{margin-top:14px}}
.iss .it{{display:grid;grid-template-columns:40px 1fr;gap:4px 10px;padding:9px 0;border-bottom:1.5px dashed #E6DFC9}}
.iss .it:last-child{{border:none}}
.iss .no{{grid-row:span 2;width:34px;height:34px;border-radius:50%;background:var(--ink);color:var(--yel);font-size:18px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-top:2px}}
.iss .tt{{font-size:23px;font-weight:900}}
.iss .ln{{font-size:19px;color:var(--soft)}}
.iss .ln::before{{content:"→ 내 돈: ";font-weight:900;color:var(--ink)}}
.bot{{display:grid;grid-template-columns:1.15fr 1fr;gap:14px;margin-top:14px}}
.tw{{background:var(--ink);color:#fff;border-radius:24px;padding:22px 24px}}
.tw .k,.tm .k{{font-size:18px;font-weight:900;letter-spacing:.08em;color:var(--yel)}}
.tw .big{{font-size:33px;font-weight:900;line-height:1.3;margin-top:8px;letter-spacing:-.03em}}
.tw .big .hl{{background:none;color:var(--yel)}}
.tw .b{{font-size:18px;line-height:1.55;color:rgba(255,255,255,.8);margin-top:10px}}
.tm .k{{color:#8A6A10}}
.tm .w{{font-size:30px;font-weight:900;margin-top:8px;letter-spacing:-.03em}}
.tm .b{{font-size:19px;line-height:1.55;margin-top:8px;color:var(--soft)}}
.foot{{position:absolute;left:44px;right:44px;bottom:26px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px;font-size:14px;line-height:1.5;color:#5C4A12}}
.foot .brand{{font-weight:900;font-size:20px;flex:none;color:var(--ink)}}
"""


def panel(lab, d):
    rows = "".join(f'<div class="row"><span class="n">{html.escape(n)}</span><span class="v">{html.escape(v) or "—"}</span>{chg(c)}</div>'
                   for n, v, c in d["rows"])
    return (f'<div class="p"><div class="lab">{lab}<span>{html.escape(d["asof"])}</span></div>{rows}'
            f'<div class="who">{html.escape(d["who"])}</div><div class="read"><b>읽는 법</b>{fmt(d["read"])}</div></div>')


def page():
    iss = "".join(f'<div class="it"><span class="no">{i+1}</span><span class="tt">{html.escape(t)}</span><span class="ln">{html.escape(l)}</span></div>'
                  for i, (t, l) in enumerate(ISSUES))
    return (f'<section class="card" id="c1"><div class="hd"><div><span class="pill">오늘의 시장 노트</span><h1>{html.escape(DATE)}</h1></div>'
            f'<div class="sub">투자 초보를 위한<br>숫자 읽는 법</div></div>'
            f'<div class="two">{panel("🇰🇷 한국 시장", KR)}{panel("🇺🇸 간밤 미국", US)}</div>'
            f'<div class="p iss"><div class="lab">오늘의 이슈 3<span>숫자보다 “내 돈과의 연결”</span></div>{iss}</div>'
            f'<div class="bot"><div class="tw"><div class="k">{TWIST["t"]}</div><div class="big">{fmt(TWIST["big"])}</div><div class="b">{fmt(TWIST["body"])}</div></div>'
            f'<div class="p tm"><div class="k">{TERM["t"]}</div><div class="w">{html.escape(TERM["word"])}</div><div class="b">{fmt(TERM["body"])}</div></div></div>'
            f'<div class="foot"><span>{html.escape(SRC)}<br>{html.escape(NOTE)}</span><span class="brand">키움멘토 · 재무설계</span></div></section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    src = out / "_note.html"
    src.write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{page()}</body></html>', encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        over = pg.evaluate("(()=>{const f=document.querySelector('.foot').getBoundingClientRect().top;const l=[...document.querySelectorAll('.bot')].pop().getBoundingClientRect().bottom;return l-f})()")
        if over > -6:
            print("WARN layout overlap px:", over)
        pg.locator("#c1").screenshot(path=str(out / "note.png"))
        b.close()
    src.unlink()
    print("ok", out)


if __name__ == "__main__":
    main()
