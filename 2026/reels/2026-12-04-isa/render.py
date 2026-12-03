"""「계좌 공부」 시리즈 릴스 렌더러 (어제 바뀐 세금 틀 재사용) (음악 없음).
벤치마크: 유튜브 쇼츠 '코인세금 또 미뤄짐' 형식(상단 2줄 반전 제목 고정 + 한 장면 한 숫자 + 하단 자막 박스)을
키움멘토 색(진녹 #2F4F3E · 아이보리 · 골드)으로 바꿈.
사용: python3 render.py a|b   → 같은 폴더에 MP4 + 표지 PNG
"""
import json, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).resolve().parent
FONTS = pathlib.Path("/home/user/kiwoom-cards/tools/fonts")

# ───────────────────────── 데이터 블록 (월별·회차별 수정은 여기만) ─────────────────────────
# 장면: dur(초), sub=[(시각, 자막)], foot(근거 문구), html(무대 내용; data-in=나타나는 시각, data-fx=stamp|strike|pop,
#        data-count="시작,끝,시각,접미사")
EPISODES = {
    "isa": {
        "out": "계좌공부①_ISA_음악없음",
        "chip": "계좌 공부 ① ISA",
        "t1": "이자·배당 500만 원 벌면",
        "t2": "ISA면 세금이 47만 원 줄어요",
        "cover_at": 4.8,
        "scenes": [
            {"dur": 5.6, "sub": [(0, "이자·배당으로 500만 원 벌면"), (2.6, "일반 계좌 77만 원, ISA는 29만 7천 원")],
             "foot": "예시 계산: 일반 계좌 500만 × 15.4% · ISA 일반형 (500만 − 비과세 200만) × 9.9% · 2026.12 현행 기준",
             "html": """<div class=bars>
               <div class=bar data-in=0.3><span>일반 계좌</span><b>77만</b><i>15.4%</i></div>
               <div class="bar live" data-in=1.4><span>ISA</span><b data-in=2.6 data-fx=pop style="font-size:96px">29.7만</b><i data-in=3.4 data-fx=stamp>−47만</i></div></div>"""},
            {"dur": 5.2, "sub": [(0, "ISA 안에선 이익과 손실을 합쳐요"), (2.6, "+100만, −40만이면 60만에만 세금")],
             "foot": "손익통산: ISA 안의 이익과 손실을 합친 순이익에만 과세 · 예시",
             "html": """<div class=calc>
               <div class=row data-in=0.2><span>A 이익</span><b>+ 100만 원</b></div>
               <div class=row data-in=0.9><span>B 손실</span><b>− 40만 원</b></div>
               <div class="row tot" data-in=2.6 data-fx=pop><span>세금 매기는 이익</span><b data-count="100,60,2.6,만 원">100만 원</b></div></div>"""},
            {"dur": 5.6, "sub": [(0, "단, 3년 안에 깨면"), (2.6, "아낀 세금을 다시 내요")],
             "foot": "의무 가입 기간 3년 · 기간 안에 해지하면 감면받은 세액 추징(법정 부득이한 사유 예외)",
             "html": """<div class=years>
               <div class=yr data-in=0.2>1년 차<i class=st data-in=2.6 data-fx=stamp>추징</i></div>
               <div class=yr data-in=0.7>2년 차<i class=st data-in=2.9 data-fx=stamp>추징</i></div>
               <div class="yr now" data-in=1.4 data-fx=pop>3년 이후</div></div>"""},
            {"dur": 6.2, "sub": [(0, "가입 전에 이것도 보세요"), (3.0, "꺼낸 만큼 한도는 안 돌아와요")],
             "foot": "납입 한도 연 2,000만 원 · 총 1억 원 · 직전 3년 중 금융소득종합과세 대상자는 가입 불가",
             "html": """<div class=asks>
               <div class=ask data-in=0.3>한도 <em>연 2천 · 총 1억</em></div>
               <div class=ask data-in=1.2>최근 3년 <em>금융소득종합과세</em><br>대상이었다면 가입 불가</div>
               <div class=ask data-in=3.0>중간에 꺼내면 <em>그만큼 한도 소멸</em></div></div>"""},
            {"dur": 5.0, "sub": [(0, "몰랐으면, 그냥 냈을 47만 원"), (2.4, "3년 안 쓸 돈부터 담으세요")],
             "foot": "일반 정보 · 특정 상품 권유 아님 · 원금 손실 가능 · 개인 세무 판단은 세무 전문가 확인",
             "html": """<div class=end><div data-in=0.2>몰랐으면<br>그냥 냈을</div>
               <div class=hl data-in=1.2 data-fx=pop>47만 원</div>
               <div class=next data-in=3.0>다음 편 · <b>연금저축펀드</b>, 좋은 점과 함정</div></div>"""},
        ],
    },
}
# ──────────────────────────────────────────────────────────────────────────────

CSS = """
@font-face{font-family:B;src:url('%(f)s/NotoSansKR-Black.otf')}
@font-face{font-family:M;src:url('%(f)s/NotoSansKR-Bold.otf')}
:root{--g:#1B2A4A;--g2:#14203A;--iv:#F3F6F8;--gold:#6FE3C8;--ink:#1A2233;--gray:#6F7A89;--red:#C2453A}
html,body{margin:0;width:1080px;height:1920px;background:var(--iv);font-family:M;color:var(--ink);overflow:hidden}
.bar0{position:absolute;left:0;top:0;width:1080px;height:560px;background:var(--g)}
.brand{position:absolute;left:70px;top:150px;font-size:34px;color:#BFEFE3;letter-spacing:1px}
.chip{position:absolute;right:70px;top:142px;border:3px solid var(--gold);color:var(--gold);border-radius:40px;padding:4px 24px;font-size:34px}
.t1,.t2{position:absolute;left:0;right:0;text-align:center;font-family:B;letter-spacing:-3px}
.t1{top:250px;font-size:80px;color:#fff}.t2{top:378px;font-size:66px;color:var(--gold)}
#stage{position:absolute;left:0;top:560px;width:1080px;height:800px}
.sc{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.subw{position:absolute;left:0;right:0;top:1395px;text-align:center}
.sub{display:inline-block;background:var(--g);color:#fff;font-family:B;font-size:54px;padding:14px 34px;border-radius:14px;letter-spacing:-2px;max-width:860px}
.foot{position:absolute;left:110px;right:110px;top:1520px;text-align:center;font-size:27px;color:var(--gray);line-height:1.4}
/* scene parts */
.years{display:flex;flex-direction:column;gap:22px;align-items:center}
.yr{position:relative;font-family:B;font-size:84px;color:#9AA6B5;letter-spacing:2px;width:520px;text-align:center}
.yr .st{position:absolute;right:-10px;top:8px;font-style:normal;font-size:46px;color:var(--red);border:6px solid var(--red);border-radius:10px;padding:0 14px;transform:rotate(-12deg)}
.yr.now{color:var(--g);font-size:120px;border-bottom:12px solid var(--gold)}
.big{position:relative;width:800px;height:600px;display:flex;align-items:center;justify-content:center}
.big .q,.big .ans{position:absolute;font-family:B;color:var(--g)}
.big .q{font-size:420px;color:#C8D0DA}.big .ans{font-size:360px}.big small{font-size:110px;margin-left:10px}
.calc{width:820px;display:flex;flex-direction:column;gap:26px}
.row{display:flex;justify-content:space-between;align-items:baseline;font-size:58px;border-bottom:3px dashed #C8D0DA;padding-bottom:14px}
.row span{color:var(--gray)}.row b{font-family:B}
.row.tot{border:none;background:var(--g);color:#fff;border-radius:18px;padding:22px 30px;margin-top:10px}
.row.tot span{color:#BFEFE3}.row.tot b{font-size:96px;color:var(--gold)}
.bubble{background:#fff;border:6px solid var(--g);border-radius:60px;padding:60px 70px;font-family:B;font-size:84px;text-align:center;line-height:1.3;position:relative;letter-spacing:-2px}
.bubble:after{content:'';position:absolute;left:150px;bottom:-60px;border:30px solid transparent;border-top:36px solid var(--g)}
.asks{display:flex;flex-direction:column;gap:46px;width:860px}
.ask{background:#fff;border-left:16px solid var(--gold);border-radius:14px;padding:34px 40px;font-family:B;font-size:58px;line-height:1.35;letter-spacing:-2px;box-shadow:0 6px 0 #E2E8EF}
.ask em{font-style:normal;color:var(--g)}
.end{text-align:center;font-family:B;font-size:80px;line-height:1.35;letter-spacing:-3px}
.end .hl{margin-top:34px;color:var(--g);background:linear-gradient(transparent 58%%,var(--gold) 58%%);display:inline-block}
.end .next{margin-top:56px;font-family:M;font-size:38px;color:var(--gray);letter-spacing:-1px}
.end .next b{color:var(--g)}
.houses{display:flex;align-items:flex-end;gap:40px}
.house{display:flex;flex-direction:column;align-items:center}
.roof{width:0;height:0;border-left:170px solid transparent;border-right:170px solid transparent;border-bottom:130px solid #9AA6B5}
.house .body{width:270px;height:250px;background:#D8DFE8;display:flex;align-items:center;justify-content:center;font-family:B;font-size:60px;color:#5B6676}
.house.live .roof{border-bottom-color:var(--g)}.house.live .body{background:var(--gold);color:var(--ink)}
.vs{font-family:B;font-size:80px;color:var(--gray);margin-bottom:90px}
.bars{display:flex;gap:70px;align-items:flex-end}
.bars .bar{width:340px;display:flex;flex-direction:column;align-items:center;gap:16px;position:relative}
.bars span{font-size:46px;color:var(--gray)}
.bars b{font-family:B;font-size:120px;color:#8C97A6;background:#E2E8EF;width:100%%;text-align:center;border-radius:18px;padding:70px 0}
.bars .live b{color:#fff;background:var(--g);padding:120px 0}
.bars i{font-style:normal;font-size:40px;color:var(--gray)}
.bars .live i{position:absolute;top:auto;bottom:-84px;right:60px;font-family:B;font-size:56px;color:var(--red);border:6px solid var(--red);border-radius:10px;padding:0 14px;transform:rotate(-10deg)}
.tbl{border-collapse:collapse;font-size:56px;width:920px}
.tbl th{font-size:44px;color:var(--gray);padding:10px 0 20px}
.tbl td{text-align:center;padding:26px 0;border-top:3px solid #D8DFE8;font-family:B;position:relative}
.tbl td:first-child{font-family:M;color:var(--gray);font-size:46px}
.tbl td.up{color:var(--g)}
.tbl .q2{color:#B4BDC9}.tbl .zero{position:absolute;left:0;right:0;color:var(--red);font-size:60px;top:20px;white-space:nowrap}
"""

JS = """
const S = window.SPEC; const scs=[...document.querySelectorAll('.sc')];
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
window.renderAt=(t)=>{
  let acc=0, idx=S.scenes.length-1;
  for(let i=0;i<S.scenes.length;i++){ if(t<acc+S.scenes[i].dur){idx=i;break;} acc+=S.scenes[i].dur; }
  if(t>=S.total){acc=S.total-S.scenes[idx].dur;}
  const lt=t-acc, sc=S.scenes[idx];
  scs.forEach((el,i)=>{el.style.opacity = i===idx ? ease(lt/0.25) : 0;});
  const root=scs[idx];
  root.querySelectorAll('[data-in],[data-out]').forEach(el=>{
    const a=parseFloat(el.dataset.in||'0'), o=el.dataset.out?parseFloat(el.dataset.out):1e9, fx=el.dataset.fx||'';
    let p=ease((lt-a)/0.35); if(lt>=o) p=Math.max(0,1-(lt-o)/0.15);
    el.style.opacity=p;
    if(fx==='stamp'){const s=lt<a?2.2:2.2-1.2*ease((lt-a)/0.22); el.style.scale=s;}
    else if(fx==='pop'){const k=Math.min(Math.max((lt-a)/0.35,0),1); el.style.scale=0.6+0.4*k+0.12*Math.sin(Math.PI*k);}
    else {el.style.translate='0 '+(30*(1-p))+'px';}
  });
  root.querySelectorAll('[data-count]').forEach(el=>{
    const [f,to,at,suf]=el.dataset.count.split(','); const k=ease((lt-parseFloat(at))/0.9);
    el.textContent=Math.round(parseFloat(f)+(parseFloat(to)-parseFloat(f))*k)+suf;
  });
  let s=''; sc.sub.forEach(([at,txt])=>{if(lt>=at) s=txt;});
  const sub=document.getElementById('sub'); sub.textContent=s;
  const ls=sc.sub.filter(x=>lt>=x[0]).pop(); const k=ease((lt-(ls?ls[0]:0))/0.2);
  sub.style.opacity=k; sub.style.translate='0 '+(12*(1-k))+'px';
  document.getElementById('foot').textContent=sc.foot;
};
"""


def page(ep):
    total = sum(s["dur"] for s in ep["scenes"])
    spec = {"total": total, "scenes": [{"dur": s["dur"], "sub": s["sub"], "foot": s["foot"]} for s in ep["scenes"]]}
    scenes = "".join(f'<div class=sc>{s["html"]}</div>' for s in ep["scenes"])
    return total, f"""<html><head><meta charset=utf-8><style>{CSS % {'f': FONTS.as_uri()}}</style></head><body>
<div class=bar0></div><div class=brand>키움멘토</div><div class=chip>{ep['chip']}</div>
<div class=t1>{ep['t1']}</div><div class=t2>{ep['t2']}</div>
<div id=stage>{scenes}</div><div class=subw><span class=sub id=sub></span></div><div class=foot id=foot></div>
<script>window.SPEC={json.dumps(spec, ensure_ascii=False)};{JS}</script></body></html>"""


def render(key):
    ep = EPISODES[key]
    total, html = page(ep)
    hp = D / f"_{key}.html"; hp.write_text(html, encoding="utf-8")
    mp4 = D / f"{ep['out']}.mp4"; cover = D / f"{ep['out'].replace('_음악없음', '')}_표지.png"
    n = int(round(total * 30))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30", "-c:v", "png", "-i", "-",
                           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{n/30:.3f}",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception: b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(hp.as_uri()); pg.evaluate("document.fonts.ready")
        for i in range(n):
            pg.evaluate(f"renderAt({i/30})")
            ff.stdin.write(pg.screenshot(type="png"))
        ff.stdin.close(); ff.wait()
        pg.evaluate(f"renderAt({ep['cover_at']})"); pg.screenshot(path=str(cover))
        b.close()
    hp.unlink()
    print(mp4, round(total, 1), "s")


if __name__ == "__main__":
    for k in (sys.argv[1:] or list(EPISODES)):
        render(k)


def preview(key, times, out):
    ep = EPISODES[key]; total, html = page(ep)
    hp = D / f"_{key}.html"; hp.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception: b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto(hp.as_uri()); pg.evaluate("document.fonts.ready")
        for t in times:
            pg.evaluate(f"renderAt({t})"); pg.screenshot(path=f"{out}_{t}.png")
        b.close()
    hp.unlink()
