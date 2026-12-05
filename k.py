# -*- coding: utf-8 -*-
import io
s=io.open('index.html',encoding='utf-8').read()
def rep(a,b):
    global s
    assert a in s,'MISSING '+a[:70]
    s=s.replace(a,b,1)

# 1) 입력 폼: 구분 셀렉트 추가
rep('''          <input class="f2" id="ta" type="number" placeholder="금액" inputmode="numeric" required>
          <select class="f2" id="tc"></select>
          <button class="btn primary" style="flex:none">추가</button></form>''',
'''          <input id="ta" type="number" placeholder="금액" inputmode="numeric" required style="flex:1 1 0;min-width:72px">
          <select id="tk" style="width:84px;flex:none"><option>변동비</option><option>고정비</option></select>
          <select id="tc" style="flex:1 1 0;min-width:86px"></select>
          <button class="btn primary" style="flex:none">추가</button></form>''')
# 2) 합계: 변동비 / 고정비 분리
rep('''        <ul class="hl" id="dayl"></ul>
        <div class="tot"><span>합계</span><span id="dayv">0원</span></div></div>''',
'''        <ul class="hl" id="dayl"></ul>
        <div class="tot"><span>변동비 합계</span><span id="dayv">0원</span></div>
        <div class="tot" id="dayfxr" style="display:none;border-top:0;margin-top:0;padding-top:5px;font-weight:400;font-size:.85rem;color:var(--soft)"><span>고정비</span><span id="dayf">0원</span></div></div>''')
# 3) day(): 고정비도 표시
rep('''function day(){
  var l=TX.filter(function(t){return t.d===SEL&&!isFx(t.c)}),s=0,dt=new Date(SEL);
  $('dayt').textContent=(dt.getMonth()+1)+'월 '+dt.getDate()+'일 ('+['일','월','화','수','목','금','토'][dt.getDay()]+') · '+l.length+'건';
  $('dayl').innerHTML=l.length?l.map(function(t){s+=t.a;
    return '<li><span class="cat'+(t.i?' on':'')+'">'+esc(t.c)+'</span><button class="nm">'+esc(t.m)+
      (t.o?' <span class="sub">'+esc(t.o)+'</span>':'')+(t.i?' <span class="sub">할부</span>':'')+
      '</button><span class="amt">'+num(t.a)+'</span><button class="act" data-tr="'+esc(t.id)+'">✕</button></li>'}).join('')
    :'<li class="empty">기록이 없습니다. 0원으로 마치면 도장을 받습니다.</li>';
  $('dayv').textContent=won(s);
}''',
'''function day(){
  var l=TX.filter(function(t){return t.d===SEL}),v=0,f=0,dt=new Date(SEL);
  l.sort(function(a,b){return (isFx(a.c)?1:0)-(isFx(b.c)?1:0)});
  $('dayt').textContent=(dt.getMonth()+1)+'월 '+dt.getDate()+'일 ('+['일','월','화','수','목','금','토'][dt.getDay()]+') · '+l.length+'건';
  $('dayl').innerHTML=l.length?l.map(function(t){var fx2=isFx(t.c);if(fx2)f+=t.a;else v+=t.a;
    return '<li><span class="cat'+(fx2?'':' on')+'">'+esc(t.c)+'</span><button class="nm">'+esc(t.m)+
      (t.o?' <span class="sub">'+esc(t.o)+'</span>':'')+(t.i?' <span class="sub">할부</span>':'')+
      (fx2?' <span class="sub">고정</span>':'')+
      '</button><span class="amt">'+num(t.a)+'</span><button class="act" data-tr="'+esc(t.id)+'">✕</button></li>'}).join('')
    :'<li class="empty">기록이 없습니다. 0원으로 마치면 도장을 받습니다.</li>';
  $('dayv').textContent=won(v);
  $('dayf').textContent=won(f);
  $('dayfxr').style.display=f?'flex':'none';
}''')
# 4) 카테고리 목록 전환
rep("""function render(){
  $('tc').innerHTML=vars().map(function(c){return '<option>'+c.l+'</option>'}).join('');""",
"""function fillCat(){var fx2=$('tk').value==='고정비',keep=$('tc').value;
  $('tc').innerHTML=(fx2?fixc():vars()).map(function(c){return '<option>'+c.l+'</option>'}).join('');
  if(keep&&(fx2?fixc():vars()).some(function(c){return c.l===keep}))$('tc').value=keep}
$('tk').onchange=fillCat;
function render(){
  fillCat();""")
io.open('index.html','w',encoding='utf-8').write(s)
print('ok')
