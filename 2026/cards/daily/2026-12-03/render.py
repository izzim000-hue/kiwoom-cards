#!/usr/bin/env python3
"""오늘의 돈 뉴스 — 매일 금융이슈 카드 3장(노란 톤). python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (매일 수정은 여기만) ─────────────────────────
DATE = "12월 3일"
ASOF = "2026.12.3 기준"
TITLE = "내 돈에 닿는\n==뉴스 4가지=="
ISSUES = [  # (아이콘, 이름, 큰 숫자, 한 줄 설명, 꼬리표)
    ("💱", "원·달러 환율", "1,321원", "3일 15:30 · 장중 1,318.5원", "2년 2개월 만 최저"),
    ("🏦", "기준금리", "3.25%", "11.26 한은 3.00% → 3.25%", "0.25%p 인상"),
    ("🛒", "11월 소비자물가", "2.7%", "근원물가는 2.9%로 오름", "12월 근원 3% 내외 전망"),
    ("🏛️", "금융위 내년 예산", "9.6조원", "올해의 2배 · 서민·청년 지원", "예산 확정"),
]
IMPACT = [  # (아이콘, 이름, 누구에게, 영향 한 줄)
    ("💱", "환율", "해외여행·직구·유학 송금", "같은 달러를 ==더 적은 원화==로 삽니다. 반대로 달러 예금·해외주식은 ==원화로 바꾼 평가액==이 줄 수 있어요."),
    ("🏦", "기준금리", "변동금리 대출이 있는 집", "금리가 바뀌는 날 ==이자가 오를 수== 있어요. 내 대출의 ==다음 변경일==부터 확인."),
    ("🛒", "물가", "예금·적금에 돈을 둔 집", "이자가 붙어도 물가가 더 오르면 ==살 수 있는 양==은 그대로이거나 줄어요."),
    ("🏛️", "정부 예산", "청년 자녀·서민금융 대상", "청년미래적금 1.4조 · 햇살론 6,106억 등 ==내년 신청 조건== 발표를 챙기세요."),
]
WHY = {
    "kicker": "오늘의 숫자 하나",
    "big": "연 3% 예금,\n세금 떼면 ==2.54%==\n11월 물가는 ==2.7%==",
    "body": "이자는 붙었는데 돈의 힘은 줄어드는 셈입니다.\n저는 뉴스를 볼 때 '오른다·내린다'보다 '내 통장 어느 칸에 닿나'를 먼저 봅니다.\n오늘 체크한 칸 하나만 확인해 보세요.",
}
FOOT1 = "출처: 글로벌이코노믹(12.3, 서울외환시장 15:30) · 국제뉴스(12.2, 한국은행 11.26 결정) · 아주경제(12.2, 국가데이터처·한국은행) · 파이낸셜뉴스(12.3, 금융위원회)"
FOOT2 = "개인별 영향은 대출 조건·보유 자산에 따라 다릅니다. 일반 정보이며 투자·세무 판단이 아닙니다."
FOOT3 = "예시 계산: 연 3% × (1 − 이자소득세 15.4%) = 2.54%. 실제 금리·세율은 상품·과세 유형마다 다릅니다."
# ────────────────────────────────────────────────────────

import html, re
FONT = (Path(__file__).resolve().parents[4] / "tools/fonts").as_uri()


def fmt(s):
    s = html.escape(s)
    s = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s, flags=re.S)
    return s.replace("\n", "<br>")


CSS = f"""
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Regular.otf);font-weight:400}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Bold.otf);font-weight:700}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Black.otf);font-weight:900}}
:root{{--yel:#F7C948;--ink:#1C1A15;--muted:#7C7362;--soft:#4A4436;--cream:#FFF8E1}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#888;font-family:NK,'Noto Color Emoji';color:var(--ink);word-break:keep-all}}
.ic{{font-family:'Noto Color Emoji'}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden}}
.top{{position:absolute;left:64px;right:64px;top:50px;display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:700;letter-spacing:.1em}}
.top .pill{{background:var(--ink);color:var(--yel);padding:7px 16px;border-radius:30px;letter-spacing:.06em}}
.foot{{position:absolute;left:64px;right:64px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:16px;line-height:1.5}}
.foot .brand{{font-weight:900;font-size:21px;flex:none}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
/* 1 */
.g{{background:var(--yel)}}
.g .foot{{color:#5C4A12}}
.g .date{{position:absolute;left:64px;top:128px;font-size:34px;font-weight:900}}
.g .title{{position:absolute;left:64px;right:64px;top:182px;font-size:86px;font-weight:900;letter-spacing:-.045em;line-height:1.22}}
.g .title .hl{{background:var(--ink);color:var(--yel);padding:0 16px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.g .big4{{position:absolute;right:30px;top:60px;font-size:380px;font-weight:900;line-height:1;color:rgba(255,255,255,.35)}}
.g .grid{{position:absolute;left:52px;right:52px;top:470px;display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.g .cell{{height:350px;background:#fff;border-radius:26px;padding:28px 30px 26px;display:flex;flex-direction:column;box-shadow:0 7px 0 rgba(28,26,21,.12)}}
.g .hd{{display:flex;align-items:center;gap:12px}}
.g .ico{{width:56px;height:56px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center;font-size:30px}}
.g .nm{{font-size:25px;font-weight:700;color:var(--soft)}}
.g .num{{font-size:76px;font-weight:900;margin-top:22px;letter-spacing:-.045em;line-height:1}}
.g .det{{font-size:20px;color:var(--muted);margin-top:14px;line-height:1.4}}
.g .tag{{margin-top:auto;align-self:flex-start;font-size:19px;font-weight:900;padding:6px 16px;border-radius:30px;background:var(--ink);color:var(--yel)}}
/* 2 */
.ck{{background:var(--cream)}}
.ck .band{{position:absolute;left:0;right:0;top:0;height:330px;background:var(--yel)}}
.ck .foot{{color:var(--muted)}}
.ck .t2{{position:absolute;left:64px;right:64px;top:126px;font-size:76px;font-weight:900;line-height:1.15;letter-spacing:-.04em}}
.ck .t2 em{{font-style:normal;background:var(--ink);color:var(--yel);padding:0 16px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.ck .tbl{{position:absolute;left:52px;right:52px;top:296px}}
.ck .r{{display:grid;grid-template-columns:76px 1fr 50px;align-items:center;min-height:212px;background:#fff;border-radius:22px;margin-bottom:14px;padding:22px 24px 22px 20px;box-shadow:0 5px 0 rgba(28,26,21,.08)}}
.ck .ico{{font-size:42px;align-self:start;margin-top:4px}}
.ck .k{{font-size:21px;font-weight:900;color:var(--soft)}}
.ck .k span{{font-weight:700;color:var(--muted);margin-left:8px}}
.ck .q{{font-size:28px;font-weight:700;line-height:1.45;margin-top:8px}}
.box{{display:block;width:36px;height:36px;border:2.5px solid var(--ink);border-radius:9px;margin-left:auto}}
/* 3 */
.wy{{background:var(--ink);color:#fff}}
.wy .top .pill{{background:var(--yel);color:var(--ink)}}.wy .top span:last-child{{color:var(--ink)}}
.wy .foot{{color:rgba(255,255,255,.55)}}
.wy .dot{{position:absolute;right:-120px;top:-120px;width:460px;height:460px;border-radius:50%;background:var(--yel)}}
.wy .kick{{position:absolute;left:64px;top:300px;font-size:26px;font-weight:900;color:var(--yel);letter-spacing:.08em}}
.wy .big{{position:absolute;left:64px;right:64px;top:352px;font-size:84px;font-weight:900;line-height:1.25;letter-spacing:-.045em}}
.wy .big .hl{{background:none;color:var(--yel)}}
.wy .body{{position:absolute;left:64px;right:110px;top:770px;font-size:30px;line-height:1.75;color:rgba(255,255,255,.85);border-left:6px solid var(--yel);padding-left:30px}}
"""


def top(i, n, right=""):
    return (f'<div class="top"><span class="pill">오늘의 돈 뉴스</span>'
            f'<span>{right or f"{i:02d} / {n:02d}"}</span></div>')


def foot(t):
    return f'<div class="foot"><span>{html.escape(t)}</span><span class="brand">키움멘토 · 재무설계</span></div>'


def c1(n):
    g = "".join(f'<div class="cell"><div class="hd"><span class="ico ic">{ic}</span><span class="nm">{html.escape(nm)}</span></div>'
                f'<div class="num">{html.escape(num)}</div><div class="det">{html.escape(det)}</div>'
                f'<div class="tag">{html.escape(tag)}</div></div>' for ic, nm, num, det, tag in ISSUES)
    return (f'<section class="card g" id="c1"><div class="big4">{len(ISSUES)}</div>{top(1, n, html.escape(ASOF))}'
            f'<div class="date">{html.escape(DATE)}</div><div class="title">{fmt(TITLE)}</div>'
            f'<div class="grid">{g}</div>{foot(FOOT1)}</section>')


def c2(n):
    rows = "".join(f'<div class="r"><div class="ico ic">{ic}</div><div><div class="k">{html.escape(nm)}<span>· {html.escape(who)}</span></div>'
                   f'<div class="q">{fmt(q)}</div></div><div><i class="box"></i></div></div>' for ic, nm, who, q in IMPACT)
    return (f'<section class="card ck" id="c2"><div class="band"></div>{top(2, n)}'
            f'<div class="t2">그래서 <em>내 돈은?</em></div>'
            f'<div class="tbl">{rows}</div>{foot(FOOT2)}</section>')


def c3(n):
    return (f'<section class="card wy" id="c3"><div class="dot"></div>{top(3, n)}<div class="kick">{fmt(WHY["kicker"])}</div>'
            f'<div class="big">{fmt(WHY["big"])}</div><div class="body">{fmt(WHY["body"])}</div>'
            f'{foot(FOOT3)}</section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    n = 3
    page = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{c1(n)}{c2(n)}{c3(n)}</body></html>'
    src = out / "_cards.html"; src.write_text(page, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(1, n + 1):
            pg.locator(f"#c{i}").screenshot(path=str(out / f"card_{i}.png"))
        b.close()
    src.unlink()
    from PIL import Image
    w, h, gap = 540, 675, 20
    sheet = Image.new("RGB", (n * w + (n + 1) * gap, h + 2 * gap), "#D9DCD6")
    for i in range(n):
        sheet.paste(Image.open(out / f"card_{i+1}.png").resize((w, h)), (gap + i * (w + gap), gap))
    sheet.save(out / "preview.png")
    print("ok", out)


if __name__ == "__main__":
    main()
