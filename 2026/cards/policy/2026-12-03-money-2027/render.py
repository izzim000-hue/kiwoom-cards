#!/usr/bin/env python3
"""2027 달라지는 돈 9가지 — 키움멘토 점검표 톤 3장. python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ── 데이터 블록 (수정은 여기만) ─────────────────────────────
ASOF = "2026.12.3 기준"
SRC = "출처: 고용노동부 고시 · 보건복지부 · 국회 본회의(12.2) 의결 보도"
GROUPS = [
    ("들어오는 돈", [
        ("최저임금", "시급 10,700원", "월 환산 223만 6,300원", "확정"),
        ("아이맞이지원금", "최대 2,000만원", "27년 출생아 · 첫째 1,000만원", "법 개정 중"),
        ("아동수당 개편", "월 20만원", "절반은 지역상품권 · 27.7 목표", "법 개정 중"),
    ]),
    ("돌려받는 돈 · 받을 자격", [
        ("월세 세액공제", "한도 1,400만원", "현행 1,000만원 · 무주택 대상", "국회 통과"),
        ("근로장려금", "최대 360만원", "맞벌이 · 총소득 5,200만원 미만*", "국회 통과"),
        ("기준 중위소득", "4인 월 692만원", "각종 복지 지원의 기준선", "확정"),
    ]),
    ("나가는 돈", [
        ("국민연금 보험료율", "9.5% → 10%", "직장인 본인 부담 5%", "확정"),
        ("1주택 종부세 공제", "12억 → 14억원", "실거주 1주택자만", "국회 통과"),
        ("가상자산 과세", "2029년으로 유예", "2027년 시행 → 2년 미뤄짐", "국회 통과"),
    ]),
]
CHECKS = [  # (항목, 이것 하나만 확인)
    ("최저임금", "시급 받는 가족이 있다면 ==명세서 시급== 확인"),
    ("아이맞이지원금", "출산 예정일이 ==2027년 1월 1일 이후==인가"),
    ("아동수당 개편", "2027년 기준 ==10세 미만== 자녀가 있나"),
    ("월세 세액공제", "무주택 · 총급여 8천만원 이하 · ==이체 내역== 있나"),
    ("근로장려금", "맞벌이 ==총소득 5,200만원 미만==인가 (재산 요건 별도)"),
    ("기준 중위소득", "우리 집 소득이 기준의 ==몇 %==인지 알고 있나"),
    ("국민연금", "월급 300만원이면 ==한 달 7,500원== 더 냅니다"),
    ("1주택 종부세", "실거주 1주택 · ==공시가격 14억== 이하인가"),
    ("가상자산 과세", "투자 중이면 ==거래 기록==을 모아 두고 있나"),
]
WHY = {
    "kicker": "키움멘토의 판단",
    "big": "뉴스는 9가지,\n==내 돈에 닿는 칸은\n몇 개였나요?==",
    "body": "바뀐 제도는 다 좋아 보이지만, 내 통장에 닿는 건 몇 칸뿐입니다.\n저는 새 제도를 볼 때 '얼마'보다 '내가 해당되나'를 먼저 봅니다.\n체크한 칸만 따로 저장해 두세요. 숫자는 댓글로 남겨 주셔도 좋아요.",
}
FOOT1 = SRC + ". * 근로장려금 금액·소득요건은 정부안 기준. '법 개정 중'은 국회 심의 결과에 따라 바뀔 수 있습니다."
FOOT2 = "실제 지급·공제 여부는 소득·재산 요건과 신청에 따라 달라집니다. 일반 정보이며 세무 판단이 아닙니다."
# ────────────────────────────────────────────────────────

import html, re
FONT = Path("/home/user/kiwoom-cards/tools/fonts").as_uri()
BADGE = {"확정": "b-ok", "국회 통과": "b-pass", "법 개정 중": "b-wip"}


def fmt(s):
    s = html.escape(s)
    s = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s, flags=re.S)
    return s.replace("\n", "<br>")


ICON = {"최저임금": "💰", "아이맞이지원금": "👶", "아동수당 개편": "🧒", "월세 세액공제": "🏠", "근로장려금": "💵",
        "기준 중위소득": "📊", "국민연금 보험료율": "🧓", "국민연금": "🧓", "1주택 종부세 공제": "🏡", "1주택 종부세": "🏡",
        "가상자산 과세": "🪙"}

CSS = f"""
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Regular.otf);font-weight:400}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Bold.otf);font-weight:700}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Black.otf);font-weight:900}}
:root{{--yel:#F7C948;--yel2:#FFE58A;--ink:#1C1A15;--muted:#7C7362;--soft:#4A4436;--cream:#FFF8E1}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#888;font-family:NK,'Noto Color Emoji';color:var(--ink);word-break:keep-all}}
.ic{{font-family:'Noto Color Emoji'}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden}}
.top{{position:absolute;left:64px;right:64px;top:50px;display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:700;letter-spacing:.12em}}
.top .pill{{background:var(--ink);color:var(--yel);padding:7px 16px;border-radius:30px;letter-spacing:.06em}}
.foot{{position:absolute;left:64px;right:64px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:17px;line-height:1.5}}
.foot .brand{{font-weight:900;font-size:21px;flex:none}}
.hl{{background:linear-gradient(transparent 58%,var(--yel) 58%)}}
/* 1 */
.g{{background:var(--yel)}}
.g .foot{{color:#5C4A12}}
.g .title{{position:absolute;left:64px;right:64px;top:112px;font-size:84px;font-weight:900;letter-spacing:-.045em;line-height:1.28}}
.g .title em{{font-style:normal;background:var(--ink);color:var(--yel);padding:0 16px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.g .big9{{position:absolute;right:40px;top:70px;font-size:330px;font-weight:900;line-height:1;color:rgba(255,255,255,.35);letter-spacing:-.06em}}
.g .grid{{position:absolute;left:52px;right:52px;top:345px}}
.g .lab{{display:inline-flex;align-items:center;gap:10px;margin:0 0 10px 12px;font-size:21px;font-weight:900}}
.g .lab b{{background:var(--ink);color:var(--yel);border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-size:17px}}
.g .row{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:16px}}
.g .cell{{height:222px;background:#fff;border-radius:22px;padding:18px 20px 16px;display:flex;flex-direction:column;box-shadow:0 6px 0 rgba(28,26,21,.12)}}
.g .hd{{display:flex;align-items:center;gap:10px}}
.g .ico{{width:46px;height:46px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center;font-size:25px}}
.g .nm{{font-size:21px;font-weight:700;color:var(--soft)}}
.g .num{{font-size:36px;font-weight:900;margin-top:12px;letter-spacing:-.04em;line-height:1.15}}
.g .det{{font-size:17px;color:var(--muted);margin-top:6px;line-height:1.4}}
.g .badge{{margin-top:auto;align-self:flex-start;font-size:17px;font-weight:900;padding:5px 14px;border-radius:30px}}
.b-ok{{background:var(--ink);color:var(--yel)}}
.b-pass{{background:var(--yel);color:var(--ink)}}
.b-wip{{border:2px dashed var(--ink);color:var(--ink)}}
/* 2 */
.ck{{background:var(--cream)}}
.ck .band{{position:absolute;left:0;right:0;top:0;height:320px;background:var(--yel)}}
.ck .foot{{color:var(--muted)}}
.ck .t2{{position:absolute;left:64px;right:64px;top:128px;font-size:72px;font-weight:900;line-height:1.15;letter-spacing:-.04em}}
.ck .t2 em{{font-style:normal;background:var(--ink);color:var(--yel);padding:0 16px 4px;border-radius:14px;display:inline-block;line-height:1.12}}
.ck .t2 small{{display:block;font-size:24px;font-weight:700;color:#5C4A12;margin-top:18px;letter-spacing:0}}
.ck .tbl{{position:absolute;left:52px;right:52px;top:296px}}
.ck .r{{display:grid;grid-template-columns:58px 200px 1fr 46px;align-items:center;height:86px;background:#fff;border-radius:18px;margin-bottom:10px;padding:0 20px 0 16px;box-shadow:0 4px 0 rgba(28,26,21,.08)}}
.ck .ico{{font-size:30px}}
.ck .k{{font-size:20px;font-weight:900;color:var(--soft)}}
.ck .q{{font-size:24px;font-weight:700;line-height:1.35}}
.box{{display:block;width:34px;height:34px;border:2.5px solid var(--ink);border-radius:9px;margin-left:auto}}
/* 3 */
.wy{{background:var(--ink);color:#fff}}
.wy .top .pill{{background:var(--yel);color:var(--ink)}}.wy .top span:last-child{{color:var(--ink)}}
.wy .foot{{color:rgba(255,255,255,.55)}}
.wy .dot{{position:absolute;right:-120px;top:-120px;width:460px;height:460px;border-radius:50%;background:var(--yel)}}
.wy .kick{{position:absolute;left:64px;top:300px;font-size:24px;font-weight:900;color:var(--yel);letter-spacing:.08em}}
.wy .big{{position:absolute;left:64px;right:64px;top:350px;font-size:80px;font-weight:900;line-height:1.25;letter-spacing:-.045em}}
.wy .big .hl{{background:none;color:var(--yel)}}
.wy .body{{position:absolute;left:64px;right:120px;top:800px;font-size:29px;line-height:1.75;color:rgba(255,255,255,.82);border-left:6px solid var(--yel);padding-left:30px}}
"""


def top(i, n, right):
    return (f'<div class="top"><span class="pill">2027 정책 노트</span>'
            f'<span>{right if i == 1 else f"{i:02d} / {n:02d}"}</span></div>')


def foot(t):
    return f'<div class="foot"><span>{html.escape(t)}</span><span class="brand">키움멘토 · 재무설계</span></div>'


def c1(n):
    g = ""
    for k, (lab, cells) in enumerate(GROUPS):
        g += f'<div class="lab"><b>{k+1}</b>{html.escape(lab)}</div><div class="row">'
        for nm, num, det, st in cells:
            g += (f'<div class="cell"><div class="hd"><span class="ico ic">{ICON[nm]}</span><span class="nm">{html.escape(nm)}</span></div>'
                  f'<div class="num">{html.escape(num)}</div>'
                  f'<div class="det">{html.escape(det)}</div><div class="badge {BADGE[st]}">{st}</div></div>')
        g += "</div>"
    return (f'<section class="card g" id="c1"><div class="big9">9</div>{top(1, n, html.escape(ASOF))}'
            f'<div class="title">2027년 달라지는<br><em>내 돈</em> 9가지</div>'
            f'<div class="grid">{g}</div>{foot(FOOT1)}</section>')


def c2(n):
    rows = "".join(f'<div class="r"><div class="ico ic">{ICON[a]}</div><div class="k">{html.escape(a)}</div><div class="q">{fmt(q)}</div>'
                   f'<div><i class="box"></i></div></div>' for a, q in CHECKS)
    return (f'<section class="card ck" id="c2"><div class="band"></div>{top(2, n, "")}'
            f'<div class="t2"><em>나 해당?</em> 이것만 체크</div>'
            f'<div class="tbl">{rows}</div>{foot(FOOT2)}</section>')


def c3(n):
    return (f'<section class="card wy" id="c3"><div class="dot"></div>{top(3, n, "")}<div class="kick">{fmt(WHY["kicker"])}</div>'
            f'<div class="big">{fmt(WHY["big"])}</div><div class="body">{fmt(WHY["body"])}</div>'
            f'{foot("일반 정보 · 특정 상품 권유가 아닙니다")}</section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    n = 3
    page = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{c1(n)}{c2(n)}{c3(n)}</body></html>'
    src = Path(__file__).with_name("_cards.html"); src.write_text(page, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(1, n + 1):
            pg.locator(f"#c{i}").screenshot(path=str(out / f"card_{i}.png"))
        b.close()
    from PIL import Image
    w, h, gap = 540, 675, 20
    sheet = Image.new("RGB", (n * w + (n + 1) * gap, h + 2 * gap), "#D9DCD6")
    for i in range(n):
        sheet.paste(Image.open(out / f"card_{i+1}.png").resize((w, h)), (gap + i * (w + gap), gap))
    sheet.save(out / "preview.png")
    print("ok", out)


if __name__ == "__main__":
    main()
