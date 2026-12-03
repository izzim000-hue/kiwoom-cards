#!/usr/bin/env python3
"""돈 공부 계좌 노트 No.1 ISA — 노란 톤 5장. python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (수정은 여기만) ─────────────────────────────
SERIES = "계좌 공부 노트"
NO = "No.1 ISA"
ASOF = "2026.12.4 기준 · 현행 일반 ISA"
COVER = {
    "title": "ISA,\n==좋다는 말==만\n들으셨나요?",
    "sub": "세금 혜택 바구니인 건 맞습니다.\n그런데 담기 전에 알아 둘 규칙이 있습니다.",
    "tiles": [("👍", "장점 3", "세금을 덜 내는 구조"),
              ("✋", "단점 3", "묶이는 기간과 한도"),
              ("⚠️", "주의 4", "가입 전에 꼭 볼 것")],
}
PROS = {
    "title": "==장점==\n이래서 좋다고 합니다",
    "rows": [
        ("➕", "이익과 손실을 합쳐서 계산", "손익통산",
         "바구니 안에서 A는 +100만, B는 -40만이면\n세금은 남은 +60만에만 매깁니다."),
        ("🎁", "이익 일정액까지 세금 0원", "200만원 · 서민형 400만원",
         "서민형: 총급여 5천만원 이하 또는 종합소득 3,800만원 이하.\n농어민형도 400만원."),
        ("✂️", "넘는 이익은 낮은 세율로 끝", "9.9% 분리과세",
         "보통 이자·배당 세금은 15.4%.\n다른 소득과 합쳐 계산되지 않습니다."),
    ],
}
CONS = {
    "title": "==단점==\n좋다고만 하진 않습니다",
    "rows": [
        ("🔒", "3년은 지나야 혜택이 남습니다", "의무 가입 3년",
         "3년 안에 해지하면 감면받은 세금을 다시 냅니다.\n(법에서 정한 부득이한 사유는 예외)"),
        ("📏", "넣을 수 있는 돈에 한도", "연 2,000만원 · 총 1억원",
         "못 채운 해의 한도는 다음 해로 넘어갑니다.\n그래도 큰돈을 한 번에 넣기는 어렵습니다."),
        ("📉", "세금 혜택이지, 수익 보장이 아닙니다", "원금 손실 가능",
         "바구니 안에 무엇을 담느냐에 따라\n손실이 날 수 있습니다. 예금과 다릅니다."),
    ],
}
CAUTIONS = {
    "title": "==주의사항==\n가입 전에 체크",
    "rows": [
        ("🚫", "가입 자격", "최근 3년 중 한 번이라도 ==금융소득종합과세== 대상이었다면 가입 불가"),
        ("💸", "중간에 꺼내기", "넣은 원금 안에서는 꺼낼 수 있지만, ==꺼낸 만큼 한도가 되살아나지 않음=="),
        ("🌏", "담을 수 있는 것", "해외 주식을 ==직접== 살 수는 없음 (국내 상장 상품으로)"),
        ("📰", "개편 뉴스", "12월 2일 국회 통과는 ==새 '생산적금융 ISA'== 신설. 세부 요건은 시행령 확인 필요"),
    ],
}
WHY = {
    "kicker": "키움멘토의 판단",
    "big": "ISA는 '세금 바구니'.\n담기 전에\n==3년 안 쓸 돈인가==부터.",
    "body": "혜택이 크다는 말보다 먼저, 이 돈이 언제 필요한지 봅니다.\n3년 안에 써야 할 돈이라면 바구니보다 통장이 맞을 수 있습니다.\n다음 편은 연금저축펀드, 같은 방식으로 정리합니다.",
}
FOOT = ("출처: 조세특례제한법(ISA 과세특례) · 2026.12.2 국회 본회의 의결 보도. "
        "세율 9.9%는 지방소득세 포함. 일반 정보이며 세무 판단이 아닙니다.")
# ────────────────────────────────────────────────────────

import html, re
FONT = Path(__file__).resolve().parents[4].joinpath("tools/fonts").as_uri()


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
.top{{position:absolute;left:64px;right:64px;top:50px;display:flex;justify-content:space-between;align-items:center;font-size:21px;font-weight:700;letter-spacing:.08em}}
.top .pill{{background:var(--ink);color:var(--yel);padding:8px 18px;border-radius:30px;letter-spacing:.04em}}
.foot{{position:absolute;left:64px;right:64px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:17px;line-height:1.5}}
.foot .brand{{font-weight:900;font-size:21px;flex:none}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
.title{{position:absolute;left:64px;right:64px;font-weight:900;letter-spacing:-.045em}}
.title .hl,.t2 .hl{{background:var(--ink);color:var(--yel);padding:0 16px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
/* cover */
.cv{{background:var(--yel)}}
.cv .foot{{color:#5C4A12}}
.cv .title{{top:150px;font-size:104px;line-height:1.24}}
.cv .sub{{position:absolute;left:64px;right:64px;top:630px;font-size:34px;font-weight:700;line-height:1.55;color:#3A3220}}
.cv .tiles{{position:absolute;left:52px;right:52px;top:860px;display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.cv .tile{{background:#fff;border-radius:26px;height:330px;padding:32px 26px;display:flex;flex-direction:column;box-shadow:0 7px 0 rgba(28,26,21,.12)}}
.cv .tile .ic{{font-size:56px}}
.cv .tile b{{font-size:44px;font-weight:900;margin-top:18px;letter-spacing:-.03em}}
.cv .tile span{{font-size:24px;color:var(--muted);margin-top:10px;line-height:1.4;font-weight:700}}
/* pros / cons */
.pc{{background:var(--yel)}} .pc.cons{{background:var(--cream)}}
.pc.cons .band{{position:absolute;left:0;right:0;top:0;height:340px;background:var(--yel)}}
.pc .foot{{color:#5C4A12}} .pc.cons .foot{{color:var(--muted)}}
.t2{{position:absolute;left:64px;right:64px;top:118px;font-size:72px;font-weight:900;line-height:1.3;letter-spacing:-.04em}}
.pc .list{{position:absolute;left:52px;right:52px;top:378px}}
.pc .row{{background:#fff;border-radius:26px;height:270px;margin-bottom:18px;padding:28px 34px;display:grid;grid-template-columns:86px 1fr;column-gap:22px;box-shadow:0 7px 0 rgba(28,26,21,.12)}}
.pc .ico{{width:86px;height:86px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center;font-size:44px}}
.pc.cons .ico{{background:#FFF1BF}}
.pc .h{{font-size:30px;font-weight:900;color:var(--soft);letter-spacing:-.02em}}
.pc .num{{font-size:46px;font-weight:900;letter-spacing:-.04em;margin-top:6px}}
.pc .det{{font-size:24px;color:var(--muted);line-height:1.5;margin-top:10px;font-weight:700}}
/* cautions */
.ck{{background:var(--cream)}}
.ck .band{{position:absolute;left:0;right:0;top:0;height:340px;background:var(--yel)}}
.ck .foot{{color:var(--muted)}}
.ck .tbl{{position:absolute;left:52px;right:52px;top:378px}}
.ck .r{{display:grid;grid-template-columns:74px 1fr 50px;align-items:center;min-height:196px;background:#fff;border-radius:24px;margin-bottom:16px;padding:22px 28px 22px 24px;box-shadow:0 5px 0 rgba(28,26,21,.08)}}
.ck .ico{{font-size:46px}}
.ck .k{{font-size:25px;font-weight:900;color:var(--muted)}}
.ck .q{{font-size:31px;font-weight:700;line-height:1.42;margin-top:6px;letter-spacing:-.02em}}
.box{{display:block;width:40px;height:40px;border:3px solid var(--ink);border-radius:10px;margin-left:auto}}
/* why */
.wy{{background:var(--ink);color:#fff}}
.wy .top .pill{{background:var(--yel);color:var(--ink)}}.wy .top span:last-child{{color:var(--ink)}}
.wy .foot{{color:rgba(255,255,255,.55)}}
.wy .dot{{position:absolute;right:-120px;top:-120px;width:460px;height:460px;border-radius:50%;background:var(--yel)}}
.wy .kick{{position:absolute;left:64px;top:300px;font-size:26px;font-weight:900;color:var(--yel);letter-spacing:.08em}}
.wy .big{{position:absolute;left:64px;right:64px;top:356px;font-size:84px;font-weight:900;line-height:1.28;letter-spacing:-.045em}}
.wy .big .hl{{background:none;color:var(--yel)}}
.wy .body{{position:absolute;left:64px;right:110px;top:820px;font-size:31px;line-height:1.75;color:rgba(255,255,255,.85);border-left:6px solid var(--yel);padding-left:30px}}
"""
N = 5


def top(i, right=""):
    return (f'<div class="top"><span class="pill">{SERIES} · {NO}</span>'
            f'<span>{html.escape(right) if right else f"{i:02d} / {N:02d}"}</span></div>')


def foot(t):
    return f'<div class="foot"><span>{html.escape(t)}</span><span class="brand">키움멘토 · 재무설계</span></div>'


def c_cover():
    tiles = "".join(f'<div class="tile"><span class="ic">{i}</span><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>'
                    for i, a, b in COVER["tiles"])
    return (f'<section class="card cv" id="c1">{top(1, ASOF)}<div class="title">{fmt(COVER["title"])}</div>'
            f'<div class="sub">{fmt(COVER["sub"])}</div><div class="tiles">{tiles}</div>'
            f'{foot("저장해 두고 가입 전에 한 번 더 보세요")}</section>')


def c_pc(i, d, cls):
    rows = "".join(f'<div class="row"><div class="ico ic">{ic}</div><div><div class="h">{html.escape(h)}</div>'
                   f'<div class="num">{html.escape(n)}</div><div class="det">{fmt(t)}</div></div></div>'
                   for ic, h, n, t in d["rows"])
    band = '<div class="band"></div>' if cls == "cons" else ""
    return (f'<section class="card pc {cls}" id="c{i}">{band}{top(i)}<div class="t2">{fmt(d["title"])}</div>'
            f'<div class="list">{rows}</div>{foot(FOOT)}</section>')


def c_ck(i):
    rows = "".join(f'<div class="r"><div class="ico ic">{ic}</div><div><div class="k">{html.escape(k)}</div>'
                   f'<div class="q">{fmt(q)}</div></div><div><i class="box"></i></div></div>'
                   for ic, k, q in CAUTIONS["rows"])
    return (f'<section class="card ck" id="c{i}"><div class="band"></div>{top(i)}<div class="t2">{fmt(CAUTIONS["title"])}</div>'
            f'<div class="tbl">{rows}</div>{foot(FOOT)}</section>')


def c_why(i):
    return (f'<section class="card wy" id="c{i}"><div class="dot"></div>{top(i)}<div class="kick">{fmt(WHY["kicker"])}</div>'
            f'<div class="big">{fmt(WHY["big"])}</div><div class="body">{fmt(WHY["body"])}</div>'
            f'{foot("일반 정보 · 특정 상품 권유가 아닙니다")}</section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    body = c_cover() + c_pc(2, PROS, "pros") + c_pc(3, CONS, "cons") + c_ck(4) + c_why(5)
    page = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
    src = Path(__file__).with_name("_cards.html"); src.write_text(page, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(1, N + 1):
            pg.locator(f"#c{i}").screenshot(path=str(out / f"card_{i}.png"))
        b.close()
    from PIL import Image
    w, h, gap = 432, 540, 16
    sheet = Image.new("RGB", (N * w + (N + 1) * gap, h + 2 * gap), "#D9DCD6")
    for i in range(N):
        sheet.paste(Image.open(out / f"card_{i+1}.png").resize((w, h)), (gap + i * (w + gap), gap))
    sheet.save(out / "preview.png")
    print("ok", out)


if __name__ == "__main__":
    main()
