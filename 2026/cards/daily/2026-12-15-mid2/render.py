#!/usr/bin/env python3
"""오늘의 시장 노트 — 네이비·민트 4장(1080x1440): ①시황 한 장 ②오늘의 용어 3 ③이슈 한 걸음 더 ④처음부터 알아야 할 기본기.
python3 render.py OUT_DIR"""
import sys
from pathlib import Path

# ══ 데이터 블록 (매일 수정은 여기만, 확인 안 된 값은 "" → '확인 중') ══
DATE = "2026년 12월 15일 화요일"
KR = {"t": "국내 주요지표", "asof": "12.14 마감", "rows": [
    ("코스피", "5,131.24", "+1.32%"),
    ("원·달러", "1,320원대", ""),
], "sub": "코스닥 734.17(+3.71%) · 기관 순매수, 외국인 순매도",
   "tip": "반등했지만 ==외국인은 이틀 연속 대규모 순매도==."}
US = {"t": "간밤의 미국 증시", "asof": "12.14 현지 마감", "rows": [
    ("나스닥", "23,308.75", "−1.18%"),
    ("S&P500", "6,984.58", "−1.15%"),
    ("다우존스", "48,499.55", "−1.01%"),
], "tip": "기술주·금융주가 함께 빠져 ==S&P500이 7,000 아래==로."}
ISSUES = [
    ("AI 투자 자금 우려 재부각", "데이터센터 공사 자금 문제로 중단 보도"),
    ("고금리 장기화 부담", "12/9 인상 + 내년 두 차례 추가 인상 시사"),
    ("은행주 약세", "금융망 사이버 공격 우려 보도 · JP모건 약 −3%"),
    ("오라클 실적, 예상 웃돎", "매출 +38% · 시간외 +3%대, 수주잔고는 감소"),
]
CHIPS = {"t": "미국 금리·물가·고용", "asof": "최근 발표", "rows": [
    ("기준금리(12/9 인상)", "4.00~4.25%", "+0.25%p"),
    ("점도표 2027년 말", "4.6%", ""),
    ("11월 소비자물가", "3.7%", ""),
    ("11월 일자리 · 실업률", "−6천 · 4.0%", ""),
], "tip": "고용은 식는데 ==물가가 높아 금리를 못 내리는== 구도."}
ETF = {"t": "코스피 외국인 수급", "asof": "순매도 규모", "rows": [
    ("12월 11일(−5.36%)", "약 2.7조 원", ""),
    ("12월 14일(+1.32%)", "9,600억 원대", ""),
], "tip": "지수가 올라도 ==외국인 매도는 이어졌어요==."}
MACRO = {"t": "증권가가 보는 이번 주", "asof": "보도 인용", "rows": [
    ("NH투자증권 코스피 예상 범위", "5,000~5,900", ""),
], "nochg": True, "sub": "대신증권: 오라클 실적이 AI 인프라 투자 지속성의 분기점",
   "tip": "물가·소비가 강하면 ==금리 인상 논리가 커져 반등이 제한==될 수 있다는 시각(대신증권)."}

TERMS = [  # 나스닥이 내린 이유 3: (제목, 한 줄, 사실, 숫자, 연결 고리)
    ("AI 투자 ‘돈줄’ 우려",
     "대형 데이터센터 공사가 자금 문제로 멈췄다는 보도(이투데이·블록미디어).",
     "AI 인프라는 ==빚과 투자금==으로 짓는 부분이 커요.",
     "엔비디아·메타 등 대형 기술주 약세, 나스닥 −1.18%.",
     "돈줄이 막히면 ==반도체 주문 기대==가 먼저 흔들려요."),
    ("고금리 장기화",
     "12/9 기준금리 4.00~4.25%로 인상, 점도표는 내년 두 차례 추가 인상 시사.",
     "11월 물가 3.7%로 ==연준 목표 2%와 거리==가 있어요.",
     "2027년 말 금리 예상(중간값) 4.1% → 4.6%.",
     "금리가 높으면 ==먼 미래 이익의 가치==가 깎여 성장주에 부담."),
    ("금융주 동반 약세",
     "금융망 사이버 공격 우려 보도에 대형 은행주 하락.",
     "AP는 ‘높은 금리가 경기를 늦출 걱정’으로 설명했어요.",
     "JP모건 약 −3%, 뱅크오브아메리카·웰스파고 약 −2%.",
     "기술주에 금융주까지 빠지면 ==지수 전체==가 눌려요."),
]
DEEP = [  # 오늘 코스피에 닿는 경로 3: (제목, 경로, 확인할 숫자, 주의)
    ("반도체 경로",
     "미국 AI·기술주 약세 → 국내 반도체 대형주 심리.",
     "삼성전자·SK하이닉스 시가와 외국인 매매.",
     "한·미 반도체가 ==다르게 움직인 날==도 있었어요(12/11)."),
    ("외국인 수급 경로",
     "고금리·달러 → 외국인 자금 이동.",
     "외국인 순매도가 ==사흘째 이어지는지==.",
     "12/11 약 2.7조, 12/14 9,600억 원대 순매도."),
    ("실적 경로",
     "이번 주 오라클·마이크론 실적 → AI 수요 확인.",
     "실적보다 ==다음 분기 안내(가이던스)==.",
     "결과가 나오기 전엔 ==방향을 단정하지== 않아요."),
]
ORCL = {"t": "오라클 2분기 성적표", "asof": "9~11월 · 미국 14일 발표", "rows": [
    ("매출 (시장 예상 213억)", "221억 달러", "+38%"),
    ("조정 주당순이익 (예상 1.89)", "2.04달러", ""),
    ("클라우드 인프라 매출", "100억 달러", "+146%"),
    ("수주잔고 (전 분기 6,640억)", "6,380억 달러", "감소"),
    ("잉여현금흐름 (전 분기 −54억)", "−244억 달러", ""),
], "nochg": True, "tip": "시간외 주가 ==+3%대==(정규장 종가 대비, 발표 직후 기준)."}
ORCL_GOOD = ["매출·이익이 ==시장 예상보다 높았어요==.", "구글·메타 등 ==420억 달러 신규 계약==.", "연간 매출 900억 달러 이상 안내 유지."]
ORCL_BAD = ["수주잔고가 ==전 분기보다 줄었어요==.", "설비투자 308억 달러로 ==현금 유출이 커졌어요==.", "분기 중 200억 달러를 주식·채권으로 조달."]
WEEK = [  # (한국 시각, 일정, 볼 숫자)
    ("15일(화) 밤", "미국 11월 생산자물가", "예상 전년 대비 +5.8%"),
    ("16일(수) 밤", "미국 11월 소매판매", "소비가 버티는지"),
    ("17일(목)", "유럽중앙은행 결정 · 미 상무장관 청문회", "엔비디아 수출 통제 언급"),
    ("18일(금) 새벽", "마이크론 실적", "아래 기준 숫자"),
    ("18일(금)", "일본은행 결정 · 미국 선물·옵션 만기", "변동성 확대 가능"),
]
MU = {"t": "마이크론 기준 숫자", "asof": "회사 안내 vs 시장 예상", "rows": [
    ("매출 회사 안내", "615억 달러", "±15억"),
    ("매출 시장 예상", "618억~620억", ""),
    ("조정 총이익률 안내 (직전 87.0%)", "약 86.25%", ""),
    ("주당순이익 안내 / 예상", "38.15 / 약 38달러", ""),
], "nochg": True, "tip": "숫자보다 ==다음 분기 안내와 메모리 가격 전망==에 시장이 더 반응하곤 해요."}
BASICS = [  # 거시를 읽는 기준 6 (제목, 풀이)
    ("금리는 할인율", "금리가 오르면 미래 이익의 현재 가치가 줄어요."),
    ("물가가 금리를 정한다", "물가가 목표를 넘으면 인하가 어려워요."),
    ("고용은 경기 체온", "일자리 감소는 경기 둔화 신호로 읽혀요."),
    ("달러와 외국인", "외국인 매매는 환율과 함께 봐요."),
    ("실적은 가이던스까지", "지난 성적보다 다음 안내가 더 중요할 때가 많아요."),
    ("보도와 공시 구분", "‘~라는 보도’는 확인 전 정보예요."),
]
CLOSING = "오늘 장에서 볼 것: 이 성적표가 ==국내 AI·반도체 심리==와\n==외국인 순매도 규모==에 어떻게 반영되는지예요."
SRC = "출처: 서울신문·뉴데일리·한국경제(국내 12.14) · 이투데이·블록미디어·AP(미국 12.14) · 헤럴드경제·서울신문·파이낸셜뉴스·뉴스핌(거시)"
SRC4 = "출처: 아주경제·글로벌이코노믹·뉴스1(12.15 06시대) · StockAnalysis·TradingKey(12.14 현지) · 오라클 발표 자료 기준 보도"
SRC5 = "출처: 이투데이·데일리안·서울경제·파이낸셜뉴스·이슈온·헤럴드경제(12.12~14 주간 전망) · Admirals·TradingKey·Blockonomi(마이크론)"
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
         "반도체": "#E0562A", "ETF로 보는 차이": "#6B3FC8", "간밤 한국 관련 지표": "#0E8A93", "간밤 경제지표 · 유가": "#0E8A93", "미국 경제지표 · 금리 · 유가": "#0E8A93", "금요일 미국 증시": "#2356C9", "이번 주 큰 일정": "#0E8A93", "FOMC 결과": "#0E8A93", "미국 11월 소비자물가": "#0E8A93", "금요일 국제유가": "#0E8A93", "미국 은행주": "#0E8A93", "미국 금리·물가·고용": "#2356C9", "코스피 외국인 수급": "#16935F", "이번 주 확인할 일정": "#6B3FC8"}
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
    return (f'<section class="card" id="c3">{head(3, "어젯밤 나스닥이 ==내린 이유 3==", "보도된 사실과 확인된 숫자로만 정리했어요.")}{t}'
            f'{foot(html.escape(SRC))}</section>')


def c3():
    g = "".join(f"<li>{fmt(x)}</li>" for x in ORCL_GOOD)
    bd = "".join(f"<li>{fmt(x)}</li>" for x in ORCL_BAD)
    return (f'<section class="card" id="c4">{head(4, "새벽에 나온 ==오라클 실적==", "AI 투자 수요를 확인하는 성적표(한국 15일 06시 발표).")}<div class="stack">{panel(ORCL)}'
            f'<div class="gb"><div class="p cl" style="--c:#16935F"><div class="lab"><b>좋게 본 점</b></div><ul>{g}</ul></div>'
            f'<div class="p cl" style="--c:#D2352F"><div class="lab"><b>걱정한 점</b></div><ul>{bd}</ul></div></div></div>'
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
