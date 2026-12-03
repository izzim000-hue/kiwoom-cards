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


CSS = f"""
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Regular.otf);font-weight:400}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Bold.otf);font-weight:700}}
@font-face{{font-family:NK;src:url({FONT}/NotoSansKR-Black.otf);font-weight:900}}
:root{{--green:#2A2416;--yel:#F7C928;--ink:#221D12;--muted:#7A6E4E;--line:#EADDB0;--paper:#FFF6D2;--gold:#9A6B12}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#888;font-family:NK;color:var(--ink);word-break:keep-all}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden;background:var(--paper)}}
.top{{position:absolute;left:60px;right:60px;top:46px;display:flex;justify-content:space-between;font-size:22px;color:var(--muted)}}
.top b{{color:var(--green);font-weight:700}}
.foot{{position:absolute;left:60px;right:60px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px;font-size:19px;color:var(--muted);line-height:1.4}}
.foot .brand{{font-weight:700;color:var(--green);font-size:22px;flex:none}}
.hl{{background:linear-gradient(transparent 55%,#FFD43B 55%)}}
/* grid */
.g .title{{position:absolute;left:60px;right:60px;top:96px;font-size:84px;font-weight:900;letter-spacing:-.035em;line-height:1.08}}
.g .title em{{font-style:normal;background:linear-gradient(transparent 58%,var(--yel) 58%)}}
.g .sub{{position:absolute;left:62px;top:290px;font-size:27px;color:#4E4530}}
.g .sub b{{color:var(--green)}}
.g .grid{{position:absolute;left:60px;right:60px;top:350px}}
.g .lab{{height:46px;display:flex;align-items:center;gap:12px;font-size:23px;font-weight:700;color:var(--ink);background:var(--yel);padding:0 20px;margin-top:14px}}
.g .lab:first-child{{margin-top:0}}
.g .row{{display:grid;grid-template-columns:repeat(3,1fr);border:2px solid var(--ink);border-top:none;background:#fff}}
.g .cell{{height:236px;padding:20px 18px 16px;border-left:1px solid var(--line);display:flex;flex-direction:column;align-items:center;text-align:center}}
.g .cell:first-child{{border-left:none}}
.g .nm{{font-size:29px;font-weight:900;letter-spacing:-.02em}}
.g .num{{font-size:34px;font-weight:900;color:var(--green);margin-top:10px;letter-spacing:-.03em}}
.g .det{{font-size:20px;color:var(--muted);margin-top:8px;line-height:1.3}}
.g .badge{{margin-top:auto;font-size:21px;font-weight:700;padding:4px 18px;border-radius:4px}}
.b-ok{{background:var(--ink);color:var(--yel)}}
.b-pass{{border:2px solid var(--green);color:var(--green)}}
.b-wip{{border:2px dashed var(--gold);color:#8A6A36}}
/* check */
.ck .t2{{position:absolute;left:84px;right:84px;top:120px;font-size:60px;font-weight:900;line-height:1.25;letter-spacing:-.02em}}
.ck .t2 small{{display:block;font-size:28px;font-weight:400;color:#4E4530;margin-top:14px;letter-spacing:0}}
.ck .tbl{{position:absolute;left:84px;right:84px;top:315px;border-top:3px solid var(--ink);border-bottom:3px solid var(--ink)}}
.ck .h,.ck .r{{display:grid;grid-template-columns:230px 1fr 90px;align-items:center}}
.ck .h{{height:58px;font-size:22px;font-weight:700;color:var(--muted);border-bottom:1.5px solid var(--ink)}}
.ck .r{{min-height:88px;border-top:1px solid var(--line);padding:10px 0}}
.ck .r:nth-child(2){{border-top:none}}
.ck .k{{font-size:25px;font-weight:900;color:var(--green)}}
.ck .q{{font-size:26px;font-weight:700;line-height:1.38;padding-right:10px}}
.ck .c{{display:flex;justify-content:center}}
.box{{display:block;width:38px;height:38px;border:3px solid var(--ink);border-radius:5px;background:#fff}}
/* why */
.wy{{background:var(--yel);color:var(--ink)}}
.wy .top{{color:#6B5716;left:84px;right:84px;top:72px}}.wy .top b{{color:var(--ink)}}
.wy .foot{{color:#6B5716;left:84px;right:84px;bottom:64px}}.wy .foot .brand{{color:var(--ink)}}
.wy .kick{{position:absolute;left:84px;top:250px;font-size:30px;font-weight:700;color:#6B5716}}
.wy .big{{position:absolute;left:84px;right:84px;top:320px;font-size:76px;font-weight:900;line-height:1.3;letter-spacing:-.02em}}
.wy .big .hl{{background:linear-gradient(transparent 58%,#FFF6D2 58%);color:var(--ink)}}
.wy .body{{position:absolute;left:84px;right:84px;top:780px;font-size:33px;line-height:1.65;color:#3A3220;border-top:2px solid rgba(34,29,18,.35);padding-top:40px}}
"""


def top(i, n, right):
    return (f'<div class="top"><span><b>키움멘토 점검표</b> · 2027 달라지는 돈</span>'
            f'<span>{right if i == 1 else f"{i:02d} / {n:02d}"}</span></div>')


def foot(t):
    return f'<div class="foot"><span>{html.escape(t)}</span><span class="brand">키움멘토 · 재무설계</span></div>'


def c1(n):
    g = ""
    for lab, cells in GROUPS:
        g += f'<div class="lab">{html.escape(lab)}</div><div class="row">'
        for nm, num, det, st in cells:
            g += (f'<div class="cell"><div class="nm">{html.escape(nm)}</div><div class="num">{html.escape(num)}</div>'
                  f'<div class="det">{html.escape(det)}</div><div class="badge {BADGE[st]}">{st}</div></div>')
        g += "</div>"
    return (f'<section class="card g" id="c1">{top(1, n, html.escape(ASOF))}'
            f'<div class="title">2027년 달라지는<br><em>내 돈</em> 9가지</div>'
            f'<div class="sub">다음 장에서 <b>나 해당?</b> 한 줄씩 체크해 보세요 →</div>'
            f'<div class="grid">{g}</div>{foot(FOOT1)}</section>')


def c2(n):
    rows = "".join(f'<div class="r"><div class="k">{html.escape(k)}</div><div class="q">{fmt(q)}</div>'
                   f'<div class="c"><i class="box"></i></div></div>' for k, q in CHECKS)
    return (f'<section class="card ck" id="c2">{top(2, n, "")}'
            f'<div class="t2">나 해당? 이것 하나만<small>9칸을 다 볼 필요는 없습니다. 내 칸만 찾으면 됩니다.</small></div>'
            f'<div class="tbl"><div class="h"><div>항목</div><div>이것 하나만 확인</div><div style="text-align:center">해당</div></div>{rows}</div>'
            f'{foot(FOOT2)}</section>')


def c3(n):
    return (f'<section class="card wy" id="c3">{top(3, n, "")}<div class="kick">{fmt(WHY["kicker"])}</div>'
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
