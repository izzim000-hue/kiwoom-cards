#!/usr/bin/env python3
"""오늘의 시장 노트 — 네이비·민트 4장(1080x1440): ①시황 한 장 ②오늘의 용어 3 ③이슈 한 걸음 더 ④처음부터 알아야 할 기본기.
python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ══ 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" → '확인 중') ══
DATE = "2026년 12월 10일 목요일"
KR = {"t": "국내 주요지표", "asof": "12.9 마감", "rows": [
    ("코스피", "5,260.88", "−1.27%"),
    ("원·달러", "1,320원 안팎", ""),
], "sub": "코스닥 724.63(−0.67%) · 외국인·기관 순매도",
   "tip": "FOMC 결과를 앞두고 ==반도체 대형주가 약세==였어요."}
US = {"t": "간밤의 미국 증시", "asof": "12.9 현지 마감", "rows": [
    ("나스닥", "24,063.38", "+0.16%"),
    ("S&P500", "7,258.07", "+0.01%"),
    ("다우존스", "50,735.17", "−0.01%"),
], "tip": "금리 인상에도 3대 지수는 ==거의 제자리==였어요."}
ISSUES = [
    ("미국 기준금리 0.25%p 인상", "연 4.00~4.25% · 12명 만장일치 · 올해 두 번째"),
    ("내년 두 차례 추가 인상 시사", "2027년 말 금리 예상(중간값) 4.1% → 4.6%"),
    ("미국 반도체 +3.29% 반등", "필라델피아 반도체지수 · 전날 약세 뒤 반등"),
    ("국내 반도체는 약세", "삼성전자 −2.46% · SK하이닉스 −3.23%"),
]
CHIPS = {"t": "반도체", "asof": "12.9 마감", "rows": [
    ("필라델피아 반도체지수(미국)", "", "+3.29%"),
    ("삼성전자(국내)", "", "−2.46%"),
    ("SK하이닉스(국내)", "", "−3.23%"),
], "tip": "한국장이 끝난 뒤 ==미국 반도체가 반등==했어요. 시차가 있어요."}
ETF = {"t": "ETF로 보는 차이", "asof": "12.9 현지", "rows": [
    ("S&P500 따라가는 ETF", "지수와 거의 같이", "≈ +0.01%"),
    ("반도체지수", "기초 지수", "+3.29%"),
], "tip": "==3배 ETF는 하루 움직임의 약 3배==가 목표예요."}
MACRO = {"t": "FOMC 결과", "asof": "12.9 미국 발표", "rows": [
    ("미국 기준금리", "4.00~4.25%", "+0.25%p"),
    ("표결", "12명 만장일치", ""),
    ("2027년 말 예상(중간값)", "4.6%", ""),
    ("미국 11월 소비자물가", "10일 발표", ""),
], "tip": "점도표는 ==위원들의 예상==일 뿐, 약속은 아니에요."}

TERMS = [  # (말, 한 줄 정의, 비유, 오늘 숫자로 보면, 내 돈과 연결)
    ("점도표",
     "연준 위원들이 앞으로의 금리 수준을 각자 점으로 찍어 모은 표.",
     "위원들이 그린 ==금리 예상 지도==.",
     "2027년 말 예상 중간값이 4.1%에서 4.6%로 올라감.",
     "==예상이 바뀌면 시장 금리==도 먼저 움직이곤 해요."),
    ("매파와 비둘기파",
     "매파는 물가를 잡으려 금리 인상 쪽, 비둘기파는 경기를 살피며 인하 쪽.",
     "==브레이크파와 액셀파==.",
     "인상 결정에 12명 모두 찬성. 의장은 물가 안정 의지를 강조.",
     "어느 쪽 목소리가 큰지가 ==금리 방향의 힌트==예요."),
    ("만장일치",
     "표결에 참여한 위원 모두가 같은 결정에 찬성한 것.",
     "회의실 ==모든 손이 같은 쪽==으로.",
     "이번 FOMC 인상 결정은 12명 만장일치.",
     "반대표가 없다는 건 ==방향에 대한 확신==으로 읽혀요."),
]
DEEP = [  # (제목, 무슨 일?, 왜 반응?, 초보 체크)
    ("미국 금리, 또 0.25%p 올랐다",
     "연 4.00~4.25%로 인상. 올해 두 번째 인상이에요.",
     "이미 ==예상된 결정==이라 지수 변화는 작았어요.",
     "예상된 뉴스는 ==가격에 먼저== 들어가 있어요."),
    ("내년에 두 번 더?",
     "점도표 중간값이 2027년 말 4.6%로 올라갔어요.",
     "‘더 오른다’는 ==예상==이 새로 생긴 셈이에요.",
     "점도표는 ==바뀔 수 있는 예상==이에요."),
    ("한국은 내리고, 미국 반도체는 반등",
     "국내 반도체 약세 뒤 밤사이 미국 반도체지수 +3.29%.",
     "두 시장은 ==열리는 시간이 달라==요.",
     "‘간밤 미국’을 보는 이유가 이거예요."),
]
BASICS = [  # 처음부터 알아야 할 기본기 (제목, 풀이) — 한 칸 2줄 이내
    ("기준금리는 돈의 기본값", "예금·대출 금리가 이 숫자를 따라가요."),
    ("예상된 뉴스는 덜 움직인다", "놀라움이 클 때 시장이 크게 움직여요."),
    ("결정보다 다음 신호", "이번 결정과 함께 앞으로의 힌트를 봐요."),
    ("중간값의 뜻", "가운데 순서의 값. 평균과 달라요."),
    ("한국과 미국은 시차", "한국장 뒤에 미국장이 열려요."),
    ("내 대출 금리 확인", "변동금리인지 고정금리인지 알아 두세요."),
]
CLOSING = "금리가 바뀌는 날일수록 질문은 같아요.\n==이 뉴스가 내 돈 어느 칸에 닿는가?=="
SRC = "출처: 뉴스핌·아주경제·뉴데일리(국내 12.9) · 이투데이·서울신문·블록미디어·헤럴드경제·서울경제(미국 12.9)"
NOTE = "공부용 일반 정보 · 매수·매도 권유 아님 · 과거 수치는 미래를 보장하지 않음"
# ══════════════════════════════════════════════════════════

import html, re
FONT = (Path(__file__).resolve().parents[4] / "tools/fonts").as_uri()
W, H, N = 1080, 1440, 5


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
:root{{--bg:linear-gradient(165deg,#1B3A63 0%,#12294A 100%);--navy:#0F2340;--pn:#FFFFFF;--pn2:#E6F7F1;--mint:#14B08F;--mint2:#0F7F68;--tx:#0F2340;--mu:#34475F;--line:#DCE6EE;--up:#D63B3B;--dn:#1F5FCC}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#333;font-family:NK;color:var(--tx);word-break:keep-all}}
.card{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:var(--bg);padding:40px 40px 0}}
.card::before{{content:"";position:absolute;left:0;right:0;top:0;height:10px;background:var(--mint)}}
.hd{{position:relative;display:flex;justify-content:space-between;align-items:flex-end}}
.pill{{display:inline-block;border:1.5px solid var(--navy);background:var(--navy);color:#fff;padding:6px 16px;border-radius:30px;font-size:21px;font-weight:700;letter-spacing:.08em}}
.hd h1{{font-size:54px;font-weight:900;letter-spacing:-.04em;margin-top:12px;line-height:1.12}}
.hd .pg{{font-size:22px;font-weight:700;color:var(--mu);letter-spacing:.1em}}
.hl{{background:linear-gradient(transparent 58%,#BDEFDF 58%);color:inherit}}
h1 .hl{{background:none;color:var(--mint)}}
.stack>*{{margin-top:16px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.two .p{{padding:22px 22px 20px}}
.two .row .n{{font-size:26px}}.two .big .row .v,.two .row .v{{font-size:36px}}.two .chg{{font-size:28px;min-width:0}}
.two .row{{flex-wrap:wrap;gap:0 12px}}.two .row .n{{flex-basis:100%}}.two .row .v{{flex:1}}
.p{{background:var(--pn);border:1px solid var(--line);box-shadow:0 6px 0 rgba(0,0,0,.22);border:none !important;border-radius:22px;padding:24px 30px 22px;display:flex;flex-direction:column}}
.lab{{display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:900;margin-bottom:4px}}
.lab::before{{content:"";width:7px;height:28px;background:var(--mint);border-radius:3px;margin-right:10px}}
.lab b{{flex:1}}
.lab span{{font-size:20px;font-weight:700;color:var(--mu)}}
.row{{display:flex;align-items:baseline;gap:16px;border-bottom:1px solid var(--line);padding:7px 0}}
.row .n{{font-size:29px;font-weight:700;color:var(--mu);flex:1}}
.row .v{{font-size:38px;font-weight:900;letter-spacing:-.01em}}
.row .v.na{{font-size:22px;color:#9AA8BA;font-weight:700}}
.big .row .v{{font-size:42px}}
.chg{{font-size:31px;font-weight:900;min-width:120px;text-align:right}}.up{{color:var(--up)}}.dn{{color:var(--dn)}}
.s{{font-size:25px;color:var(--mu);font-weight:700;margin-top:6px}}
.tip{{margin-top:auto;padding-top:12px}}
.tip div{{background:var(--pn2);border-radius:14px;padding:12px 16px;font-size:26px;line-height:1.45;font-weight:700;color:var(--tx)}}
.tip b{{background:var(--navy);color:#fff;font-size:20px;padding:3px 10px;border-radius:20px;margin-right:6px;vertical-align:2px}}

.it{{display:grid;grid-template-columns:48px 1fr;gap:2px 12px;padding:12px 0;border-bottom:1px solid var(--line)}}
.it:last-child{{border:none}}
.no{{grid-row:span 2;width:38px;height:38px;border-radius:50%;background:var(--navy);color:#fff;font-size:21px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-top:2px}}
.it .tt{{font-size:34px;font-weight:900}}
.it .ln{{font-size:28px;color:var(--mu)}}
.nav{{background:linear-gradient(135deg,#14453F,#13263F)}}
.nav .x{{font-size:24px;color:#DCE5F0;line-height:1.6;margin-top:6px}}
.nav .x b{{color:var(--mint)}}
.nav .w{{display:inline-block;background:rgba(62,224,181,.14);color:var(--mint2);border-radius:20px;padding:5px 14px;font-size:22px;font-weight:700;margin:6px 8px 0 0}}
.foot{{position:absolute;left:40px;right:40px;bottom:24px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px;font-size:19px;line-height:1.45;color:var(--mu)}}
.foot .brand{{font-weight:900;font-size:22px;flex:none;color:var(--tx)}}
.foot .brand i{{font-style:normal;color:var(--mint)}}
/* 2·3·4장 */
.lead{{position:relative;font-size:28px;color:var(--mu);margin-top:8px;font-weight:700}}
.term{{margin-top:18px;background:var(--pn);border:1px solid var(--line);box-shadow:0 6px 0 rgba(0,0,0,.22);border:none !important;border-radius:20px;padding:24px 28px}}
.term h2{{font-size:36px;font-weight:900;letter-spacing:-.03em;display:flex;align-items:center;gap:12px}}
.term h2 i{{font-style:normal;background:var(--navy);color:#fff;font-size:17px;width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.term .def{{font-size:29px;color:var(--tx);margin:6px 0 10px 0;font-weight:700}}
.kv{{display:grid;grid-template-columns:150px 1fr;gap:10px 14px;margin-left:0;font-size:28px;line-height:1.42}}
.kv b{{font-size:19px;font-weight:900;color:var(--mint2);background:var(--pn2);border:1.5px solid var(--pn2);border-radius:20px;text-align:center;padding:2px 0;align-self:start;margin-top:2px}}
.kv span{{color:#26364D}}
.deep{{margin-top:20px;background:var(--pn);border:1px solid var(--line);box-shadow:0 6px 0 rgba(0,0,0,.22);border:none !important;border-radius:20px;padding:28px 30px}}
.deep h2{{font-size:36px;font-weight:900;display:flex;align-items:center;gap:12px;letter-spacing:-.02em}}
.deep h2 i{{font-style:normal;background:var(--navy);color:#fff;font-size:15px;width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.deep .kv{{margin-left:0;margin-top:14px;font-size:29px;gap:12px 14px;grid-template-columns:150px 1fr}}
.deep .kv b{{font-size:19px}}
.bas{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:26px}}
.ba{{background:var(--pn);border:1px solid var(--line);box-shadow:0 6px 0 rgba(0,0,0,.22);border:none !important;border-radius:20px;padding:26px 28px;min-height:310px}}
.ba .nn{{font-size:46px;font-weight:900;color:var(--mint);line-height:1;letter-spacing:-.04em}}
.ba h3{{font-size:34px;font-weight:900;margin-top:12px;letter-spacing:-.03em}}
.ba p{{font-size:29px;line-height:1.45;color:#26364D;margin-top:10px}}
#c4 .deep .kv{{font-size:32px}}#c4 .deep h2{{font-size:40px}}#c4 .deep .kv b{{font-size:21px}}
#c2 .row .n{{font-size:31px}}#c2 .row .v{{font-size:39px}}#c2 .row{{padding:5px 0}}#c2 .stack>*{{margin-top:14px}}#c2 .chg{{font-size:33px}}#c2 .tip div{{font-size:27px}}
.hd h1,.close{{color:#fff}}.hd h1 .hl{{color:#5EE6C2}}.lead,.hd .pg{{color:#B8C8DD !important}}.foot{{color:#9FB2CB !important}}.foot .brand{{color:#fff !important}}.foot .brand i{{color:#5EE6C2}}.pill{{background:#5EE6C2 !important;border-color:#5EE6C2 !important;color:#0F2340 !important}}.p.cl{{border:3px solid var(--c) !important}}
.cl .lab::before{{display:none}}
.cl .lab b{{flex:none;background:var(--c);color:#fff;padding:4px 18px 6px;border-radius:12px;margin-right:auto}}
.iss .it .tt{{color:#C0281F}}.iss .no{{background:#D2352F !important}}
.term,.deep,.ba{{border:3px solid var(--c) !important}}
.term h2,.deep h2{{color:var(--c)}}.term h2 i,.deep h2 i{{background:var(--c) !important}}
.ba .nn,.ba h3{{color:var(--c)}}
.kv b{{background:color-mix(in srgb,var(--c) 14%,#fff) !important;border-color:transparent !important;color:var(--c) !important}}
.close .hl{{color:#5EE6C2 !important}}.close{{border-left-color:#5EE6C2 !important}}
.close .hl{{background:none;color:var(--mint2)}}
.close{{margin-top:24px;border-left:6px solid var(--mint);padding:6px 0 6px 24px;font-size:30px;font-weight:900;line-height:1.5}}
"""


def head(i, title, lead=""):
    l = f'<div class="lead">{fmt(lead)}</div>' if lead else ""
    return (f'<div class="hd"><div><span class="pill">오늘의 시장 노트 · {html.escape(DATE[5:])}</span><h1>{fmt(title)}</h1></div>'
            f'<span class="pg">{i:02d} / {N:02d}</span></div>{l}')


def foot(t):
    return f'<div class="foot"><span>{t}</span><span class="brand">키움멘토 <i>·</i> 재무설계</span></div>'


def rows(d):
    out = ""
    for n, v, c in d["rows"]:
        vv = f'<span class="v">{html.escape(v)}</span>' if v else ('' if c else '<span class="v na">확인 중</span>')
        out += f'<div class="row"><span class="n">{html.escape(n)}</span>{vv}{chg(c) if c or v else ""}</div>'
    return out


COLOR = {"국내 주요지표": "#16935F", "간밤의 미국 증시": "#2356C9", "오늘의 핵심 이슈": "#D2352F",
         "반도체": "#E0562A", "ETF로 보는 차이": "#6B3FC8", "간밤 한국 관련 지표": "#0E8A93", "간밤 경제지표 · 유가": "#0E8A93", "미국 경제지표 · 금리 · 유가": "#0E8A93", "금요일 미국 증시": "#2356C9", "이번 주 큰 일정": "#0E8A93", "FOMC 결과": "#0E8A93"}
CYCLE = ["#2356C9", "#6B3FC8", "#16935F", "#D2352F", "#E07B00", "#0E8A93"]


def panel(d, cls=""):
    cls += f' cl" style="--c:{COLOR.get(d["t"], "#2356C9")}'
    asof = f'<span>{html.escape(d["asof"])}</span>' if d.get("asof") else ""
    sub = f'<div class="s">{html.escape(d["sub"])}</div>' if d.get("sub") else ""
    return (f'<div class="p {cls}"><div class="lab"><b>{html.escape(d["t"])}</b>{asof}</div>{rows(d)}{sub}'
            f'<div class="tip"><div><b>초보 한 줄</b>{fmt(d["tip"])}</div></div></div>')


def c1():
    iss = "".join(f'<div class="it"><span class="no">{i+1}</span><span class="tt">{html.escape(t)}</span><span class="ln">{html.escape(l)}</span></div>'
                  for i, (t, l) in enumerate(ISSUES))
    return (f'<section class="card" id="c1">{head(1, DATE)}<div class="stack"><div class="two">{panel(KR, "big")}{panel(US, "big")}</div>'
            f'<div class="p cl iss" style="--c:{COLOR["오늘의 핵심 이슈"]}"><div class="lab"><b>오늘의 핵심 이슈</b><span>시장을 움직인 이유</span></div>{iss}</div></div>'
            f'{foot(html.escape(SRC))}</section>')


def c1b():
    words = " · ".join(html.escape(t[0]) for t in TERMS)
    nav = (f'<div class="p nav"><div class="x"><b>3장</b> 오늘 꼭 알 말 — {words}</div>'
           f'<div class="x"><b>4장</b> 오늘 이슈, 한 걸음 더 · <b>5장</b> 처음부터 알아야 할 기본기</div></div>')
    return (f'<section class="card" id="c2">{head(2, "반도체 · ETF · ==FOMC 결과==")}<div class="stack">{panel(CHIPS)}{panel(ETF)}{panel(MACRO)}</div>'
            f'{foot(html.escape(NOTE))}</section>')


def c2x():
    t = "".join(f'<div class="term" style="--c:{CYCLE[k]}"><h2><i>{k+1}</i>{html.escape(w)}</h2><div class="def">{html.escape(d)}</div>'
                f'<div class="kv"><b>비유하면</b><span>{fmt(a)}</span><b>오늘 숫자로</b><span>{fmt(n)}</span><b>내 돈과 연결</b><span>{fmt(m)}</span></div></div>'
                for k, (w, d, a, n, m) in enumerate(TERMS))
    return (f'<section class="card" id="c3">{head(3, "오늘 꼭 알 말 ==3==", "오늘 시장 노트에서 막히기 쉬운 말만 골랐어요.")}{t}'
            f'{foot(html.escape("비유는 이해를 돕기 위한 단순화입니다. 레버리지 예시는 설명용 계산이며 실제 결과는 기간·수수료에 따라 다릅니다."))}</section>')


def c3():
    t = "".join(f'<div class="deep" style="--c:{CYCLE[(k+3)%6]}"><h2><i>{k+1}</i>{html.escape(h)}</h2>'
                f'<div class="kv"><b>무슨 일?</b><span>{fmt(a)}</span><b>왜 반응?</b><span>{fmt(b)}</span><b>초보 체크</b><span>{fmt(c)}</span></div></div>'
                for k, (h, a, b, c) in enumerate(DEEP))
    return (f'<section class="card" id="c4">{head(4, "오늘 이슈, ==한 걸음 더==", "뉴스 한 줄 뒤에 있는 ‘왜’를 따라가 봅니다.")}{t}'
            f'{foot(html.escape(SRC))}</section>')


def c4():
    b = "".join(f'<div class="ba" style="--c:{CYCLE[k]}"><div class="nn">{k+1:02d}</div><h3>{html.escape(h)}</h3><p>{fmt(p)}</p></div>' for k, (h, p) in enumerate(BASICS))
    return (f'<section class="card" id="c5">{head(5, "처음부터 알아야 할 ==기본기==", "시장 노트를 읽기 전에 깔아 두면 좋은 여섯 가지.")}'
            f'<div class="bas">{b}</div><div class="close">{fmt(CLOSING)}</div>{foot(html.escape(NOTE))}</section>')


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
    src = out / "_page.html"
    src.write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{c1()}{c1b()}{c2x()}{c3()}{c4()}</body></html>', encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(src.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(1, N + 1):
            gap = pg.evaluate(f"""(()=>{{const c=document.querySelector('#c{i}');const f=c.querySelector('.foot').getBoundingClientRect().top;
              const kids=[...c.children].filter(e=>!e.classList.contains('foot'));return f-Math.max(...kids.map(e=>e.getBoundingClientRect().bottom))}})()""")
            print(f"card {i} gap above footer: {gap:.0f}px" + ("  ← WARN" if gap < 8 else ""))
            pg.locator(f"#c{i}").screenshot(path=str(out / f"card_{i}.png"))
        b.close()
    src.unlink()
    from PIL import Image
    w, h, g = 324, 432, 14
    sheet = Image.new("RGB", (N * w + (N + 1) * g, h + 2 * g), "#D9DCD6")
    for i in range(N):
        sheet.paste(Image.open(out / f"card_{i+1}.png").resize((w, h)), (g + i * (w + g), g))
    sheet.save(out / "preview.png")
    print("ok", out)


if __name__ == "__main__":
    main()
