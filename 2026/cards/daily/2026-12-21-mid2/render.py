#!/usr/bin/env python3
"""오늘의 시장 노트 — 네이비·민트 4장(1080x1440): ①시황 한 장 ②오늘의 용어 3 ③이슈 한 걸음 더 ④처음부터 알아야 할 기본기.
python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ══ 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" → '확인 중') ══
DATE = "2026년 12월 21일 월요일"
KR = {"t": "국내 주요지표", "asof": "12.18 마감", "rows": [
    ("코스피", "5,150.48", "−0.06%"),
    ("원·달러", "1,338.1원", "−6.7원"),
], "sub": "코스닥 746.92(+0.47%) · 외국인 11거래일 연속 순매도",
   "tip": "마이크론 시간외 하락에 ==반도체 대형주는 보합권==."}
US = {"t": "간밤의 미국 증시", "asof": "12.18(금) 현지 마감", "rows": [
    ("나스닥", "24,888.18", "+1.92%"),
    ("S&P500", "7,301.33", "+1.46%"),
    ("다우존스", "49,574.63", "+1.23%"),
], "tip": "3거래일 연속 상승, ==나스닥 주간 약 +5.5%==."}
ISSUES = [
    ("마이크론 −6.22%", "실적은 예상 웃돌았지만 다음 분기 안내에 실망"),
    ("엔비디아 +2.50%", "반도체 안에서도 온도차"),
    ("미국 소비심리 개선(보도)", "12월 확정치가 11월보다 좋아졌어요"),
    ("이번 주 PCE·수출·성탄 휴장", "짧은 주, 굵직한 숫자 두 개"),
]
CHIPS = {"t": "금리·물가·소비", "asof": "최근 발표 · 이번 주 예상", "rows": [
    ("미국 기준금리(12/9 인상)", "4.00~4.25%", ""),
    ("미국 근원 생산자물가 (예상 +0.2%)", "+0.4%", ""),
    ("11월 PCE 물가 예상 (전년 대비)", "3.7%", ""),
    ("11월 근원 PCE 예상", "3.3%", ""),
], "nochg": True, "tip": "연준이 가장 중시하는 물가가 ==이번 주 수요일 밤== 나와요."}
ETF = {"t": "코스피 외국인 수급", "asof": "순매도 규모", "rows": [
    ("12월 16일(+0.59%)", "8,700억~9,400억", ""),
    ("12월 17일(+2.26%)", "약 4,800억 원", ""),
    ("12월 18일(−0.06%)", "약 2,900억 원", ""),
], "tip": "매도 규모는 ==사흘째 줄었지만 11거래일 연속==이에요."}
MACRO = {"t": "증권가가 보는 이번 주", "asof": "보도 인용", "rows": [
    ("NH투자증권 코스피 예상 범위", "4,800~5,800", ""),
], "nochg": True, "sub": "대신증권: 수출·PCE와 외국인 수급 개선이 연말 반등의 조건",
   "tip": "NH: 규제·추가 긴축 우려가 ==완화되면 완만한 반등==이라는 시각."}

C3_TITLE = "금요일 밤 미국이 ==오른 이유 3=="
TERMS = [  # (제목, 한 줄, 배경, 숫자, 연결 고리)
    ("소비심리 개선",
     "12월 미시간대 소비심리 확정치가 11월보다 좋아졌다는 보도.",
     "소비가 버티면 ==경기 둔화 걱정==이 줄어요.",
     "다우 +1.23%, S&P500 +1.46%.",
     "다만 강한 소비는 ==금리 인하를 늦추는== 쪽이기도 해요."),
    ("미·중 반도체 대화 기대",
     "미·중 정상의 반도체 논의와 상무장관 청문회가 걱정을 덜었다는 보도.",
     "수출 규제 ==완화 기대==가 기술주를 받쳤어요.",
     "엔비디아 +2.50%, 나스닥 3일 연속 상승.",
     "구체적 규제 변화는 ==아직 공식 발표 전==이에요."),
    ("마이크론은 반대로 하락",
     "실적은 예상을 넘었지만 다음 분기 안내가 기대에 못 미쳤어요.",
     "이미 많이 오른 주식은 ==좋은 실적에도 빠질 수== 있어요.",
     "마이크론 −6.22%(806.37달러).",
     "메모리 업황 기대는 ==삼성전자·SK하이닉스==와 같은 줄기예요."),
]
C4_TITLE = "오늘 코스피에 닿는 ==경로 3=="
C4_LEAD = "금요일 밤 큰 실적 발표가 없어 오늘 볼 경로로 정리했어요."
ORCL = {"t": "금요일까지 확인된 숫자", "asof": "12.18 기준", "rows": [
    ("마이크론 (미국 12/18)", "−6.22%", ""),
    ("엔비디아 (미국 12/18)", "+2.50%", ""),
    ("원·달러 (이틀째 하락)", "1,338.1원", ""),
    ("외국인 순매도 연속", "11거래일", ""),
], "nochg": True, "tip": "미국 지수는 올랐지만 ==메모리 대표주는 내린== 금요일이었어요."}
GOOD_T, BAD_T = "반도체 경로", "수급·환율 경로"
ORCL_GOOD = ["오늘 ==1~20일 반도체 수출== 발표.", "마이크론 하락이 ==국내 메모리주==에 닿는지.", "엔비디아 반등은 ==AI 수요 기대== 쪽."]
ORCL_BAD = ["외국인 매도 ==12거래일째==인지.", "환율 ==1,330원대==가 이어지는지.", "성탄 앞 ==거래가 줄어드는== 주."]
WEEK = [  # (한국 시각, 일정, 볼 숫자)
    ("21일(월)", "한국 12월 1~20일 수출", "반도체 수출 증가율"),
    ("23일(수) 밤", "미국 11월 PCE 물가 · 3분기 GDP 확정치", "PCE 예상 3.7%, 근원 3.3%"),
    ("24일(목)", "미국 증시 조기 폐장", "거래량 감소"),
    ("25일(금)", "성탄절 국내·미국 증시 휴장", ""),
]
MU = {"t": "마이크론 다음 분기 기준 숫자", "asof": "회사 안내 vs 시장 예상", "rows": [
    ("매출 회사 안내", "680억 달러", "±15억"),
    ("매출 시장 예상", "674억 달러", ""),
    ("조정 주당순이익 안내 / 예상", "43.50 / 42.25달러", ""),
    ("조정 총이익률 안내", "약 87%", ""),
], "nochg": True, "tip": "다음 실적까지 ==이 숫자가 메모리 업황의 기준선==이에요."}
CLOSING = "오늘 장에서 볼 것: ==1~20일 반도체 수출== 숫자와,\n외국인 순매도가 ==12거래일째로 이어지는지==예요."
SRC = "출처: 비즈니스코리아·뉴스1·세계일보·SBS Biz(국내 12.18) · 싱글리스트·톱스타뉴스·이코노미블록(미국 12.18)"
SRC4 = "출처: 싱글리스트·이코노미블록(12.19 06~08시) · 비즈니스코리아·SBS Biz·세계일보(12.18)"
SRC5 = "출처: 이비엔·뉴시안·이투데이·파이낸셜뉴스(12.19~20 주간 전망, 블룸버그 컨센서스) · 마이크론 공식 발표·Yahoo·TipRanks"
NOTE = "공부용 일반 정보 · 전망·매수·매도 권유 아님 · 과거 수치는 미래를 보장하지 않음"
# ══════════════════════════════════════════════════════════

import html, re
FONT = (Path(__file__).resolve().parents[4] / "tools/fonts").as_uri()
W, H, N = 1080, 1440, 5


def fmt(s):
    s = html.escape(s)
    return re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', s, flags=re.S).replace("\n", "<br>")


def chg(v):
    c = "up" if v.startswith("+") else "dn" if v.startswith(("−", "-", "≈ −", "감소")) else ""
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
.gb{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.gb .p{{padding:20px 22px}}.gb ul{{list-style:none;margin-top:6px}}.gb li{{font-size:26px;line-height:1.42;padding:6px 0;border-bottom:1px solid var(--line);font-weight:700;color:#26364D}}.gb li:last-child{{border:none}}
.sch{{display:grid;grid-template-columns:200px 1fr;gap:0 14px;padding:9px 0;border-bottom:1px solid var(--line);align-items:baseline}}.sch:last-child{{border:none}}
.sch .d{{font-size:25px;font-weight:900;color:var(--c)}}.sch .e{{font-size:29px;font-weight:900}}.sch .k{{grid-column:2;font-size:24px;color:var(--mu);font-weight:700}}
#c4 .row .n{{font-size:26px}}#c4 .row .v{{font-size:36px}}#c4 .chg{{font-size:29px;min-width:96px}}
#c5 .row .n{{font-size:26px}}#c5 .row .v{{font-size:34px}}#c5 .chg{{font-size:27px;min-width:80px}}
.close{{margin-top:24px;border-left:6px solid var(--mint);padding:6px 0 6px 24px;font-size:30px;font-weight:900;line-height:1.5}}
"""


def head(i, title, lead=""):
    l = f'<div class="lead">{fmt(lead)}</div>' if lead else ""
    return (f'<div class="hd"><div><span class="pill">중급 시장 노트 · {html.escape(DATE[5:])}</span><h1>{fmt(title)}</h1></div>'
            f'<span class="pg">{i:02d} / {N:02d}</span></div>{l}')


def foot(t):
    return f'<div class="foot"><span>{t}</span><span class="brand">키움멘토 <i>·</i> 재무설계</span></div>'


def rows(d):
    out = ""
    for n, v, c in d["rows"]:
        vv = f'<span class="v">{html.escape(v)}</span>' if v else ('' if c else '<span class="v na">확인 중</span>')
        out += f'<div class="row"><span class="n">{html.escape(n)}</span>{vv}{chg(c) if c or (v and not d.get("nochg")) else ""}</div>'
    return out


COLOR = {"국내 주요지표": "#16935F", "간밤의 미국 증시": "#2356C9", "증권가가 보는 이번 주": "#6B3FC8", "오라클 2분기 성적표": "#E0562A", "마이크론 기준 숫자": "#0E8A93", "오늘의 핵심 이슈": "#D2352F",
         "반도체": "#E0562A", "ETF로 보는 차이": "#6B3FC8", "간밤 한국 관련 지표": "#0E8A93", "간밤 경제지표 · 유가": "#0E8A93", "미국 경제지표 · 금리 · 유가": "#0E8A93", "금요일 미국 증시": "#2356C9", "이번 주 큰 일정": "#0E8A93", "FOMC 결과": "#0E8A93", "미국 11월 소비자물가": "#0E8A93", "금요일 국제유가": "#0E8A93", "미국 은행주": "#0E8A93", "미국 금리·물가·고용": "#2356C9", "미국 금리·물가": "#2356C9", "미국 금리·물가·소비": "#2356C9", "금리·물가·소비": "#2356C9", "마이크론 1분기 성적표": "#E0562A", "금요일까지 확인된 숫자": "#E0562A", "마이크론 다음 분기 기준 숫자": "#0E8A93", "미국 11월 소매판매": "#E0562A", "미국 11월 생산자물가": "#E0562A", "코스피 외국인 수급": "#16935F", "이번 주 확인할 일정": "#6B3FC8"}
CYCLE = ["#2356C9", "#6B3FC8", "#16935F", "#D2352F", "#E07B00", "#0E8A93"]


def panel(d, cls=""):
    cls += f' cl" style="--c:{COLOR.get(d["t"], "#2356C9")}'
    asof = f'<span>{html.escape(d["asof"])}</span>' if d.get("asof") else ""
    sub = f'<div class="s">{html.escape(d["sub"])}</div>' if d.get("sub") else ""
    return (f'<div class="p {cls}"><div class="lab"><b>{html.escape(d["t"])}</b>{asof}</div>{rows(d)}{sub}'
            f'<div class="tip"><div><b>한 줄 해석</b>{fmt(d["tip"])}</div></div></div>')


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
    return (f'<section class="card" id="c2">{head(2, "거시 · 수급 · ==이번 주==")}<div class="stack">{panel(CHIPS)}{panel(ETF)}{panel(MACRO)}</div>'
            f'{foot(html.escape(NOTE))}</section>')


def c2x():
    t = "".join(f'<div class="term" style="--c:{CYCLE[k]}"><h2><i>{k+1}</i>{html.escape(w)}</h2><div class="def">{html.escape(d)}</div>'
                f'<div class="kv"><b>배경</b><span>{fmt(a)}</span><b>숫자</b><span>{fmt(n)}</span><b>연결 고리</b><span>{fmt(m)}</span></div></div>'
                for k, (w, d, a, n, m) in enumerate(TERMS))
    return (f'<section class="card" id="c3">{head(3, C3_TITLE, "보도된 사실과 확인된 숫자로만 정리했어요.")}{t}'
            f'{foot(html.escape(SRC))}</section>')


def c3():
    g = "".join(f"<li>{fmt(x)}</li>" for x in ORCL_GOOD)
    bd = "".join(f"<li>{fmt(x)}</li>" for x in ORCL_BAD)
    return (f'<section class="card" id="c4">{head(4, C4_TITLE, C4_LEAD)}<div class="stack">{panel(ORCL)}'
            f'<div class="gb"><div class="p cl" style="--c:#16935F"><div class="lab"><b>{GOOD_T}</b></div><ul>{g}</ul></div>'
            f'<div class="p cl" style="--c:#D2352F"><div class="lab"><b>{BAD_T}</b></div><ul>{bd}</ul></div></div></div>'
            f'<div class="close">{fmt(CLOSING)}</div>{foot(html.escape(SRC4))}</section>')


def c4():
    w = "".join(f'<div class="sch"><span class="d">{html.escape(d)}</span><span class="e">{html.escape(e)}</span><span class="k">{html.escape(k)}</span></div>' for d, e, k in WEEK)
    return (f'<section class="card" id="c5">{head(5, "이번 주 ==체크포인트==", "전망이 아니라, 날짜와 기준 숫자예요(한국 시각).")}<div class="stack">'
            f'<div class="p cl" style="--c:#6B3FC8"><div class="lab"><b>이번 주 일정</b><span>한국 시각</span></div>{w}</div>{panel(MU)}</div>'
            f'{foot(html.escape(SRC5))}</section>')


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
