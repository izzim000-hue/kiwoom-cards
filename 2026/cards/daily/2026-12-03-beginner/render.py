#!/usr/bin/env python3
"""초보의 시장 노트 — 그날 마감 시장 + 초보가 막히는 말 풀이, 카드 3장(노란 톤). python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" 로 비움) ──
DATE = "12월 3일 목요일"
ASOF = "12.3 장 마감 기준"
HEADLINE = "코스피 6일 연속 상승,\n==5,500선== 위로"
NUMS = [  # (이름, 값, 등락)
    ("코스피", "5,518", "+3.17%"),
    ("원·달러 환율", "1,321원", "−4.9원"),
    ("간밤 나스닥", "24,689", "−0.45%"),
]
MOVERS = [  # 오늘 시장을 움직인 것 (제목, 한 줄)
    ("외국인·기관이 함께 샀다", "외국인 7,471억·기관 7,313억 순매수. 개인은 2조 4,040억 순매도."),
    ("간밤 미국은 불안했다", "중동 긴장으로 유가·국채금리가 오르고, 미국 반도체주는 약세."),
    ("수출은 역대 최대", "11월 수출 1,216억 달러. 달러가 많이 들어와 환율은 2년 2개월 만에 최저."),
]
TERMS = [  # (아이콘, 말, 뭐예요?, 왜 알아야 해요?)
    ("🛒", "순매수", "산 돈에서 판 돈을 뺀 값이에요. ‘외국인 7,471억 순매수’는 판 것보다 ==7,471억 더 샀다==는 뜻.",
     "큰돈이 어느 쪽으로 움직였는지 보여 줘서, ==오늘 왜 올랐나==를 읽는 첫 단서가 됩니다."),
    ("🏦", "미국 10년물 국채금리", "미국 정부가 10년 동안 돈을 빌릴 때 주는 이자예요. 지금 5.076%. ==전 세계 돈의 ‘기본 이자’==라고 보면 쉬워요.",
     "이게 오르면 ‘안전하게 받는 이자’가 커져 주식 매력은 줄고, ==대출 금리==도 따라 오를 수 있어요."),
    ("💱", "환율이 내렸다", "1달러를 사는 데 드는 원화가 줄었다는 뜻. 숫자는 내려갔지만 ==원화 힘은 세진 것==이에요.",
     "해외여행·직구는 싸지고, 달러 예금·해외주식은 ==원화로 바꾼 금액이 줄 수== 있어요."),
]
TWIST = {"kicker": "오늘의 반전", "big": "간밤 미국 반도체는\n약세였는데,\n코스피는 ==+3.17%==",
         "body": "하루 뉴스로 내일 시장을 맞히기는 어렵습니다.\n그래서 저는 숫자보다 ‘왜 움직였나’를 한 줄 적어 두라고 권합니다.\n그게 쌓이면 남의 말에 덜 흔들려요."}
SRC = "출처: 아시아경제(12.3 16:07) · 파이낸셜뉴스(12.3) · 글로벌이코노믹(12.3, 환율 15:30) · 센머니(12.3, 뉴욕 12.2 마감)"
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
.ic{{font-family:'Noto Color Emoji'}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden}}
.top{{position:absolute;left:64px;right:64px;top:50px;display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:700;letter-spacing:.1em}}
.top .pill{{background:var(--ink);color:var(--yel);padding:7px 16px;border-radius:30px;letter-spacing:.06em}}
.foot{{position:absolute;left:64px;right:64px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;gap:36px;font-size:15px;line-height:1.5}}
.foot .brand{{font-weight:900;font-size:21px;flex:none}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
.chg{{font-weight:900}}.up{{color:var(--up)}}.dn{{color:var(--dn)}}
/* 1 */
.g{{background:var(--yel)}}
.g .foot{{color:#5C4A12}}
.g .date{{position:absolute;left:64px;top:122px;font-size:32px;font-weight:900}}
.g .title{{position:absolute;left:64px;right:64px;top:172px;font-size:76px;font-weight:900;letter-spacing:-.045em;line-height:1.22}}
.g .title .hl{{background:var(--ink);color:var(--yel);padding:0 14px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.g .nums{{position:absolute;left:52px;right:52px;top:410px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.g .n{{background:#fff;border-radius:24px;padding:28px 26px;box-shadow:0 6px 0 rgba(28,26,21,.12)}}
.g .n .k{{font-size:21px;font-weight:700;color:var(--soft)}}
.g .n .v{{font-size:58px;font-weight:900;letter-spacing:-.04em;margin-top:6px}}
.g .n .chg{{font-size:30px}}
.g .mv{{position:absolute;left:52px;right:52px;top:660px;background:#fff;border-radius:24px;padding:30px 32px;box-shadow:0 6px 0 rgba(28,26,21,.12)}}
.g .mv h3{{font-size:30px;font-weight:900;margin-bottom:6px}}
.g .it{{display:grid;grid-template-columns:52px 1fr;gap:6px 14px;padding:22px 0;border-bottom:1.5px dashed #E6DFC9}}
.g .it:last-child{{border:none;padding-bottom:4px}}
.g .no{{grid-row:span 2;width:42px;height:42px;border-radius:50%;background:var(--ink);color:var(--yel);font-size:21px;font-weight:900;display:flex;align-items:center;justify-content:center}}
.g .tt{{font-size:34px;font-weight:900;letter-spacing:-.02em}}
.g .ln{{font-size:25px;color:var(--soft);line-height:1.45}}
/* 2 */
.ck{{background:var(--cream)}}
.ck .band{{position:absolute;left:0;right:0;top:0;height:300px;background:var(--yel)}}
.ck .foot{{color:var(--muted)}}
.ck .t2{{position:absolute;left:64px;right:64px;top:118px;font-size:66px;font-weight:900;line-height:1.15;letter-spacing:-.04em}}
.ck .t2 em{{font-style:normal;background:var(--ink);color:var(--yel);padding:0 14px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.ck .tbl{{position:absolute;left:52px;right:52px;top:262px}}
.ck .r{{background:#fff;border-radius:22px;margin-bottom:20px;padding:30px 32px;box-shadow:0 5px 0 rgba(28,26,21,.08)}}
.ck .w{{display:flex;align-items:center;gap:12px;font-size:38px;font-weight:900;letter-spacing:-.03em}}
.ck .w .ic{{font-size:34px}}
.ck .qa{{display:grid;grid-template-columns:136px 1fr;gap:12px 14px;margin-top:16px;font-size:25px;line-height:1.5}}
.ck .qa b{{font-size:19px;font-weight:900;background:var(--cream);border-radius:20px;padding:3px 0;text-align:center;align-self:start;margin-top:3px}}
.ck .qa b.y{{background:var(--ink);color:var(--yel)}}
/* 3 */
.wy{{background:var(--ink);color:#fff}}
.wy .top .pill{{background:var(--yel);color:var(--ink)}}.wy .top span:last-child{{color:var(--ink)}}
.wy .foot{{color:rgba(255,255,255,.55)}}
.wy .dot{{position:absolute;right:-120px;top:-120px;width:460px;height:460px;border-radius:50%;background:var(--yel)}}
.wy .kick{{position:absolute;left:64px;top:300px;font-size:26px;font-weight:900;color:var(--yel);letter-spacing:.08em}}
.wy .big{{position:absolute;left:64px;right:64px;top:352px;font-size:84px;font-weight:900;line-height:1.25;letter-spacing:-.045em}}
.wy .big .hl{{background:none;color:var(--yel)}}
.wy .body{{position:absolute;left:64px;right:110px;top:830px;font-size:30px;line-height:1.75;color:rgba(255,255,255,.85);border-left:6px solid var(--yel);padding-left:30px}}
"""


def top(i, n, right=""):
    return f'<div class="top"><span class="pill">초보의 시장 노트</span><span>{right or f"{i:02d} / {n:02d}"}</span></div>'


def foot(t):
    return f'<div class="foot"><span>{t}</span><span class="brand">키움멘토 · 재무설계</span></div>'


def c1(n):
    nums = "".join(f'<div class="n"><div class="k">{html.escape(k)}</div><div class="v">{html.escape(v) or "—"}</div>{chg(c)}</div>' for k, v, c in NUMS)
    mv = "".join(f'<div class="it"><span class="no">{i+1}</span><span class="tt">{html.escape(t)}</span><span class="ln">{html.escape(l)}</span></div>'
                 for i, (t, l) in enumerate(MOVERS))
    return (f'<section class="card g" id="c1">{top(1, n, html.escape(ASOF))}<div class="date">{html.escape(DATE)}</div>'
            f'<div class="title">{fmt(HEADLINE)}</div><div class="nums">{nums}</div>'
            f'<div class="mv"><h3>오늘 시장을 움직인 3가지</h3>{mv}</div>{foot(html.escape(SRC))}</section>')


def c2(n):
    rows = "".join(f'<div class="r"><div class="w"><span class="ic">{ic}</span>{html.escape(w)}</div>'
                   f'<div class="qa"><b>뭐예요?</b><span>{fmt(a)}</span><b class="y">왜 알아야?</b><span>{fmt(b)}</span></div></div>'
                   for ic, w, a, b in TERMS)
    return (f'<section class="card ck" id="c2"><div class="band"></div>{top(2, n)}'
            f'<div class="t2">오늘 <em>막혔을 말</em> {len(TERMS)}개</div><div class="tbl">{rows}</div>'
            f'{foot("비유는 이해를 돕기 위한 단순화입니다.")}</section>')


def c3(n):
    return (f'<section class="card wy" id="c3"><div class="dot"></div>{top(3, n)}<div class="kick">{TWIST["kicker"]}</div>'
            f'<div class="big">{fmt(TWIST["big"])}</div><div class="body">{fmt(TWIST["body"])}</div>{foot(html.escape(NOTE))}</section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    n = 3
    src = out / "_cards.html"
    src.write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{c1(n)}{c2(n)}{c3(n)}</body></html>', encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(1, n + 1):
            gap = pg.evaluate(f"""(()=>{{const c=document.querySelector('#c{i}');const f=c.querySelector('.foot').getBoundingClientRect().top;
              const b=Math.max(...[...c.querySelectorAll('.mv,.tbl,.body')].map(e=>e.getBoundingClientRect().bottom));return f-b}})()""")
            if gap < 10:
                print(f"WARN card {i} overlaps footer by {-gap:.0f}px")
            pg.locator(f"#c{i}").screenshot(path=str(out / f"card_{i}.png"))
        b.close()
    src.unlink()
    from PIL import Image
    w, h, g = 540, 675, 20
    sheet = Image.new("RGB", (n * w + (n + 1) * g, h + 2 * g), "#D9DCD6")
    for i in range(n):
        sheet.paste(Image.open(out / f"card_{i+1}.png").resize((w, h)), (g + i * (w + g), g))
    sheet.save(out / "preview.png")
    print("ok", out)


if __name__ == "__main__":
    main()
