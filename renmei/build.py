# -*- coding: utf-8 -*-
"""把公司版 index.orig.html 改成阿正自己的版本 index.html。
改設定：只改下面 CFG，重跑 `python build.py`。"""
import pathlib, re, json

HERE = pathlib.Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
src = (HERE / "index.orig.html").read_text(encoding="utf-8")
out = src
BASE = CFG["site_url"].rstrip("/") + "/"


def rep(old, new, count=1):
    global out
    n = out.count(old)
    assert n >= 1, f"找不到：{old[:60]}"
    if count == 1:
        assert n == 1, f"出現 {n} 次：{old[:60]}"
    out = out.replace(old, new)


def rex(pat, new, flags=re.S):
    global out
    out, n = re.subn(pat, new, out, flags=flags)
    assert n >= 1, f"regex 沒中：{pat[:60]}"


# ---------- head ----------
rex(r'<meta name="description".*?<title>.*?</title>',
    '<meta charset="UTF-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
    '<title>仁美映序｜北屯 11 期朝南雙拼電梯別墅・神案先生阿正</title>\n'
    '<meta name="description" content="仁美映序｜北屯 11 期・仁美國小學區，朝南雙拼電梯別墅，先建後售完工實景。最後 1 戶廣告價，留資料由神案先生阿正親自回電帶看。">\n'
    '<meta property="og:type" content="website">\n'
    f'<meta property="og:url" content="{BASE}">\n'
    '<meta property="og:title" content="仁美映序｜北屯 11 期朝南雙拼電梯別墅">\n'
    '<meta property="og:description" content="先建後售・戶戶邊間三面採光・雙層露台・自家電梯。最後 1 戶廣告價，留資料私訊給你。">\n'
    f'<meta property="og:image" content="{BASE}assets/og.jpg">\n'
    '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')

# 拿掉公司的 Clarity 與 FB 像素，換成自己的（config 有填才載入）
rex(r'<script>\s*\(function\(c,l,a,r,i\).*?</script><!-- Meta Pixel Code -->.*?<!-- End Meta Pixel Code -->',
    '<script>window.CFG=' + json.dumps({k: CFG[k] for k in ("endpoint", "pixel", "line_url", "tel", "project")}, ensure_ascii=False) + ';\n'
    'window.fbq=null;if(CFG.pixel){!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};'
    'if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}'
    '(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");fbq("init",CFG.pixel);fbq("track","PageView");}else{delete window.fbq;}</script>')

# ---------- 價格：照阿正導流策略不露表價 ----------
rep('<span>4,080萬起</span>', '<span>近期成交 3 字頭</span>')
rep('<p>4,080 萬起・5–6 房<br>邀請您走進完工實景裡細細感受。</p>',
    '<p>最後 1 戶廣告價・5–6 房<br>邀請您走進完工實景裡細細感受。</p>')
rep('<li><b>4,080萬起</b><span>總價</span></li>', '<li><b>3 字頭</b><span>近期成交</span></li>')
rep('<p class="fh-tag">2027 新春換屋專案<br>廣告價 4,080 萬・最後 1 戶</p><p class="fh-sub">專人 24 小時內回電，說明戶別並安排賞屋</p>',
    '<p class="fh-tag">2027 新春換屋專案<br>最後 1 戶廣告價・私訊給你</p><p class="fh-sub">阿正 24 小時內親自回電，說明戶別並安排賞屋</p>')
rep('留下聯絡方式與合適的時段，由專員為您預留', '留下聯絡方式與合適的時段，由阿正為您預留')
rep('歡迎向專員索取戶別價目表', '歡迎向阿正索取戶別價目表')
rep('專員會在現場陪您逐條說明', '阿正會在現場陪您逐條說明')

# ---------- 表單：加看屋時段、LINE ID、防灌水欄 ----------
rep('<input type="email" name="email" placeholder="Email（選填）" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false">',
    '<select name="when" aria-label="方便看屋的時段"><option value="">方便看屋的時段（選填）</option><option>平日白天</option><option>平日晚上</option><option>週末假日</option><option>先電話聊聊</option></select>\n'
    '<input type="text" name="lineid" placeholder="LINE ID（選填，方便傳資料給您）" autocapitalize="off" spellcheck="false">\n'
    '<input type="email" name="email" placeholder="Email（選填）" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false">\n'
    '<input type="text" name="company" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">')
rep('<p class="formnote" id="formNote"></p>',
    '<p class="formnote" id="formNote" aria-live="polite"></p>\n'
    f'<p class="form-alt">不想填表？直接 <a href="{CFG["line_url"]}" target="_blank" rel="noopener" data-track="line_form">加 LINE {CFG["line_id"]}</a> 或 <a href="tel:{CFG["tel"]}" data-track="tel_form">撥 {CFG["tel_show"]}</a></p>')

# ---------- 個人介紹區（放在預約表單前） ----------
pts = "".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in CFG["promises"])
badges = "".join(f'<span>{b}</span>' for b in CFG["badges"])
agent = f'''<!-- 阿正 -->
<section class="sec agent" id="agent">
<div class="wrap agent-grid">
<figure class="agent-fig"><img loading="lazy" decoding="async" width="800" height="1000" src="assets/agent.webp" alt="{CFG["agent_name"]}"><figcaption>{CFG["agent_title"]}</figcaption></figure>
<div>
<div class="eyebrow">Your Agent</div>
<h2 class="h2">帶您看屋的人，<br>{CFG["agent_name"]}</h2>
<div class="agent-badges">{badges}</div>
<p class="lead">{CFG["agent_intro"]}</p>
<ul class="agent-pts">{pts}</ul>
<div class="actions"><a class="btn" href="{CFG["line_url"]}" target="_blank" rel="noopener" data-track="line_agent">加 LINE {CFG["line_id"]} <span class="arr">→</span></a><a class="btn ghost" href="tel:{CFG["tel"]}" data-track="tel_agent">撥 {CFG["tel_show"]}</a></div>
</div>
</div>
</section>
'''
rep('<!-- 13. 預約 -->', agent + '<!-- 13. 預約 -->')

# ---------- 頁尾：經紀業資訊 ----------
rep('<p>預建建設・峰實建設</p>',
    f'<p>起造／建設：預建建設・峰實建設</p><p class="foot-agent">{CFG["broker_line"]}<br>聯絡：{CFG["agent_name"]}｜{CFG["tel_show"]}｜LINE {CFG["line_id"]}</p>')

# ---------- 手機底部列：LINE＋電話＋表單 ----------
rex(r'<div class="sticky">.*?</div>\s*<script>',
    '<div class="sticky">'
    f'<a class="st-ic st-line" href="{CFG["line_url"]}" target="_blank" rel="noopener" data-track="line_sticky" aria-label="加 LINE">LINE</a>'
    f'<a class="st-ic st-tel" href="tel:{CFG["tel"]}" data-track="tel_sticky" aria-label="撥電話">電話</a>'
    '<a class="btn" href="#reserve" data-track="cta_sticky">索取最後 1 戶廣告價</a>'
    '</div>\n<script>')

# ---------- 個資聲明：蒐集者改成阿正／經紀業 ----------
rep('「仁美映序」建案網站（以下稱本網站）', f'本網站（「仁美映序」看屋預約頁，由{CFG["broker_short"]} {CFG["agent_name"]}經營，以下稱本網站）')
rex(r'（三）對象：.*?建案資訊。',
    f'（三）對象：{CFG["broker_short"]}及承辦經紀人員（{CFG["agent_name"]}），以及為完成交易所需之「仁美映序」建案銷售團隊，用於安排賞屋、聯繫及提供建案資訊。')
rep('Meta、Microsoft Clarity、Cloudflare', 'Meta、Google')

# ---------- 送出：送到自己的試算表，成功才顯示成功 ----------
rex(r"var eid = 'lead_'.*?document\.getElementById\('formNote'\)\.textContent = '[^']*';",
    r"""var eid = 'lead_' + Date.now() + '_' + Math.random().toString(36).slice(2, 10);
  var note = document.getElementById('formNote'), btn = form.querySelector('button[type=submit]');
  var q = new URLSearchParams(location.search), g = function(n){ var x = form.querySelector('[name=' + n + ']'); return x ? x.value.trim() : ''; };
  var data = {project: CFG.project, event_id: eid, name: g('name'), phone: phone.value, room: rc.value, when: g('when'), lineid: g('lineid'), email: emv, company: g('company'),
    utm_source: q.get('utm_source') || '', utm_medium: q.get('utm_medium') || '', utm_campaign: q.get('utm_campaign') || '', fbclid: q.get('fbclid') ? 'y' : '', ref: document.referrer.slice(0, 200), ua: navigator.userAgent.slice(0, 160)};
  if (!CFG.endpoint) { note.textContent = '（測試模式：尚未接收件端）'; return; }
  btn.disabled = true; note.textContent = '送出中…';
  fetch(CFG.endpoint, {method: 'POST', headers: {'content-type': 'text/plain;charset=utf-8'}, body: JSON.stringify(data)})
    .then(function(r){ return r.json(); })
    .then(function(j){
      if (!j || !j.ok) throw new Error('bad');
      track('generate_lead', {form: 'reserve', event_id: eid});
      if (typeof fbq === 'function') { fbq('track', 'Lead', {content_name: CFG.project}, {eventID: eid}); }
      form.classList.add('done');
      note.innerHTML = '已收到！阿正會在 24 小時內與您聯繫。<br><a class="btn" style="margin-top:12px;width:100%" href="' + CFG.line_url + '" target="_blank" rel="noopener">加 LINE 先收資料 →</a>';
    })
    .catch(function(){
      btn.disabled = false;
      note.innerHTML = '送出沒有成功，請再按一次，或直接 <a href="' + CFG.line_url + '" target="_blank" rel="noopener">加 LINE</a>／<a href="tel:' + CFG.tel + '">撥電話</a> 給阿正。';
    });""")

# 拿掉原站的 Cloudflare 流量統計
rex(r"window\.addEventListener\('load',function\(\)\{setTimeout\(function\(\)\{var s=document\.createElement\('script'\);s\.defer=1;s\.src='https://static\.cloudflareinsights\.com/beacon\.min\.js'.*?\},0\)\}\);", '')

# ---------- 新增樣式 ----------
css = '''
.hp{position:absolute!important;left:-9999px!important;width:1px!important;height:1px!important;opacity:0!important}
.contact select{color:#fff}.contact select:invalid,.contact select option[value=""]{color:rgba(255,255,255,.6)}
.form-alt{font-size:13px;color:var(--lt-sub);text-align:center}.form-alt a,.formnote a:not(.btn){color:var(--gold-hi);text-decoration:underline;text-underline-offset:3px}
.contact.done input,.contact.done select,.contact.done fieldset,.contact.done .consent,.contact.done button[type=submit]{display:none}
.agent{background:var(--paper)}
.agent-grid{display:grid;gap:28px;align-items:center}
.agent-fig{margin:0 auto;position:relative;width:100%;max-width:300px}
@media(min-width:768px){.agent-fig{max-width:none}}
.agent-fig img{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;border-radius:13px;box-shadow:0 24px 50px rgba(29,54,40,.18)}
.agent-fig figcaption{position:absolute;left:14px;bottom:14px;background:rgba(20,40,29,.86);color:#e9d3a6;font-size:13px;letter-spacing:.12em;padding:6px 14px;border-radius:999px}
.agent-badges{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.agent-badges span{font-size:13px;letter-spacing:.06em;padding:5px 12px;border-radius:999px;background:var(--sage);color:var(--forest);font-weight:700}
.agent-pts{list-style:none;display:grid;gap:10px;margin-top:20px}
.agent-pts li{background:#fff;padding:14px 18px;border-left:3px solid var(--gold)}
.agent-pts b{display:block;color:var(--forest);font-size:15px}
.agent-pts span{display:block;color:var(--sub);font-size:14px;line-height:1.7;margin-top:2px}
.btn.ghost{background:transparent!important;color:var(--forest)!important;box-shadow:inset 0 0 0 1.5px var(--forest)!important}
.foot-agent{color:#e9dfcd}
.sticky{gap:8px!important}
.st-ic{flex:none;display:flex;align-items:center;justify-content:center;height:44px;min-width:56px;padding:0 10px;border-radius:999px;font-size:13px;font-weight:700;letter-spacing:.06em;text-decoration:none;color:#fff}
.st-line{background:#06c755}.st-tel{background:rgba(255,255,255,.14)}
.sticky .btn{flex:1!important;height:44px!important;min-height:44px!important;padding:0 12px!important;font-size:13px!important;letter-spacing:.06em!important;white-space:nowrap}
@media(min-width:768px){.agent-grid{grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:55px}}
'''
rep('</style>', css + '</style>')

(HERE / "index.html").write_text(out, encoding="utf-8")
print("ok", len(out))
