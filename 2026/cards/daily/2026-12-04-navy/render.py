#!/usr/bin/env python3
"""오늘의 시장 노트 — 네이비·민트 4장(1080x1440): ①시황 한 장 ②오늘의 용어 3 ③이슈 한 걸음 더 ④처음부터 알아야 할 기본기.
python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ══ 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" → '확인 중') ══
DATE = "2026년 12월 4일 금요일"
KR = {"t": "국내 주요지표", "asof": "12.3 마감", "rows": [
    ("코스피", "5,518.27", "+3.17%"),
    ("원·달러", "1,321.3원", "−4.9원"),
], "sub": "6거래일 연속 상승 · 외국인·기관 순매수, 개인 순매도",
   "tip": "환율은 종가 기준 ==2년 2개월 만의 최저==. 원화 힘이 세진 날이에요."}
US = {"t": "간밤의 미국 증시", "asof": "12.3 현지 마감", "rows": [
    ("나스닥", "24,773.02", "+0.34%"),
    ("S&P500", "7,405.98", "+0.06%"),
    ("다우존스", "51,156.87", "−0.20%"),
], "tip": "다우는 ==8거래일 만에 하락==. 기술주는 오르고 금융주는 쉬어 간 날."}
ISSUES = [
    ("반도체 반등, 엔비디아만 약세", "반도체지수 +3.90% · AMD·마이크론 급등 · 엔비디아 −0.8%"),
    ("젠슨 황 상원 청문회", "대중국 수출 규제 준수 여부 질의 → 엔비디아 약세"),
    ("미국 고용·서비스업 강세", "실업수당 청구 18.1만 건(57년 만 최저) · 서비스업 PMI 55.8"),
    ("금리 인상 경계 · 유가 하락", "9일 금리 인상 확률 약 92% 반영 · WTI 84.36달러(−3%)"),
]
CHIPS = {"t": "반도체", "asof": "12.3 현지", "rows": [
    ("필라델피아 반도체지수", "", "+3.90%"),
    ("AMD", "", "+7%대"),
    ("엔비디아", "", "−0.8%"),
], "tip": "같은 반도체라도 ==회사마다 반대로== 움직여요."}
ETF = {"t": "ETF로 보는 차이", "asof": "12.3 현지", "rows": [
    ("S&P500 따라가는 ETF", "지수와 거의 같이", "≈ +0.06%"),
    ("반도체지수", "기초 지수", "+3.90%"),
], "tip": "==3배 ETF는 하루 움직임의 약 3배==가 목표예요."}
MACRO = {"t": "간밤 경제지표 · 유가", "asof": "12.3 미국 발표", "rows": [
    ("신규 실업수당 청구", "18.1만 건", ""),
    ("ISM 서비스업 PMI(11월)", "55.8", ""),
    ("WTI 원유", "84.36달러", "−2.63"),
    ("브렌트유", "92.94달러", "−2.39"),
], "tip": "경기가 ==너무 좋으면== 금리 인상 부담이 돼요."}

TERMS = [  # (말, 한 줄 정의, 비유, 오늘 숫자로 보면, 내 돈과 연결)
    ("FOMC(연준 금리 회의)",
     "미국 중앙은행(연준)이 기준금리를 정하는 회의.",
     "전 세계 돈의 ==‘기본 이자’를 정하는 회의==.",
     "다음 회의는 12월 9일. 금리선물은 0.25%p 인상 확률을 약 92%로 반영.",
     "미국 금리 방향은 환율과 ==대출 금리 환경==에 영향을 줘요."),
    ("PMI(구매관리자지수)",
     "기업 구매 담당자에게 경기 체감을 묻는 지수. 50을 넘으면 ‘확장’.",
     "기업들이 재는 ==경기 체온계==.",
     "미국 11월 서비스업 PMI 55.8(전월 54.5), 9개월 만의 최고.",
     "체온이 높으면 경기가 탄탄하다는 뜻이지만, ==금리 인하 기대는 줄 수== 있어요."),
    ("신규 실업수당 청구",
     "한 주 동안 일자리를 잃고 실업수당을 처음 신청한 사람 수.",
     "고용시장의 ==주간 건강검진==.",
     "18만 1천 건. 1969년 5월 이후 가장 적은 수준.",
     "고용이 탄탄하면 ==금리를 내리기 어렵다==는 해석으로 이어지기도 해요."),
]
DEEP = [  # (제목, 무슨 일?, 왜 반응?, 초보 체크)
    ("엔비디아는 내리고, 반도체는 올랐다",
     "젠슨 황 상원 청문회 뒤 엔비디아 −0.8%, 반도체지수 +3.90%.",
     "규제 걱정은 ==그 회사에 먼저== 반영돼요.",
     "‘반도체가 올랐다’와 ‘엔비디아가 올랐다’는 다른 말이에요."),
    ("좋은 경제 뉴스가 부담이 되는 날",
     "실업수당 청구 57년 만의 최저, 서비스업 PMI 55.8.",
     "경기가 뜨거우면 ==금리 인상== 예상이 커져요.",
     "좋은 뉴스 = 주가 상승이 늘 맞진 않아요."),
    ("AI 암호 해독 우려",
     "AI 암호 해독 우려에 보안주는 급등, 가상자산은 급락.",
     "위협이 커지면 ==지키는 쪽==에 돈이 몰려요.",
     "한 뉴스가 업종마다 ==반대로== 작용할 수 있어요."),
]
BASICS = [  # 처음부터 알아야 할 기본기 (제목, 풀이) — 한 칸 2줄 이내
    ("종가가 ‘공식 점수’", "장중 숫자는 바뀌어요. 비교는 마감 가격으로."),
    ("경제지표 발표일을 본다", "고용·물가 발표 날엔 시장이 크게 움직이기 쉬워요."),
    ("좋은 뉴스 ≠ 무조건 상승", "경기가 좋으면 금리 인상 걱정이 커지기도 해요."),
    ("유가는 물가의 출발점", "기름값이 내리면 물가 부담이 줄어드는 쪽이에요."),
    ("확률도 숫자다", "‘인상 확률 92%’는 시장의 예상일 뿐, 결정은 아니에요."),
    ("한 바구니에 담지 않는다", "같은 날도 업종마다 반대로 움직여요."),
]
CLOSING = "숫자가 매일 바뀌어도 질문은 같아요.\n==이 뉴스가 내 돈 어느 칸에 닿는가?=="
SRC = "출처: 아시아경제·CBC뉴스·뉴스1·데일리안(국내 12.3) · 이투데이·서울신문·뉴스1·블록미디어·MTN·코리아타임스(미국 12.3)"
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
         "반도체": "#E0562A", "ETF로 보는 차이": "#6B3FC8", "간밤 한국 관련 지표": "#0E8A93", "간밤 경제지표 · 유가": "#0E8A93"}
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
    return (f'<section class="card" id="c2">{head(2, "반도체 · ETF · ==경제지표==")}<div class="stack">{panel(CHIPS)}{panel(ETF)}{panel(MACRO)}</div>'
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
