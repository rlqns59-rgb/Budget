# -*- coding: utf-8 -*-
import io
s=io.open('index.html',encoding='utf-8').read()
def rep(a,b):
    global s
    assert a in s,'MISSING '+a[:70]
    s=s.replace(a,b,1)

# 1) 고정비 등록 폼: 카테고리 선택 + 내역 분리
rep('''      <form class="q" id="fxform">
        <input class="f2" id="fxn" placeholder="항목  예: 보험료" style="flex:1 1 auto">
        <input id="fxa" type="number" placeholder="금액" inputmode="numeric" style="width:104px;flex:none">
        <input id="fxd" type="number" placeholder="납부일" inputmode="numeric" min="1" max="31" style="width:78px;flex:none">
        <button class="btn primary" style="flex:none">추가</button></form>''',
'''      <form class="q" id="fxform">
        <select id="fxc" style="width:118px;flex:none"></select>
        <input id="fxn" placeholder="내역  예: DB손보 실손" style="flex:1 1 auto;min-width:110px">
        <input id="fxa" type="number" placeholder="금액" inputmode="numeric" style="width:100px;flex:none">
        <input id="fxd" type="number" placeholder="납부일" inputmode="numeric" min="1" max="31" style="width:74px;flex:none">
        <button class="btn primary" style="flex:none">추가</button></form>''')
rep('''      <div class="note">이름·금액·납부일을 눌러 수정 · 월초부터 변동비 예산이 정확히 계산됩니다</div>''',
    '''      <div class="note">구분·내역·금액·납부일을 눌러 수정 · 월초부터 변동비 예산이 정확히 계산됩니다</div>''')

# 2) 카테고리 관리 섹션 추가
rep('''  <details class="sec" open>
    <summary>고정비 등록<span class="cnt" id="cfc">''',
'''  <details class="sec">
    <summary>카테고리 관리<span class="cnt" id="catc">—</span></summary>
    <div class="bd">
      <div class="ctl" id="catk"><button class="chip" data-ck="변동비" aria-pressed="true">변동비</button><button class="chip" data-ck="고정비">고정비</button></div>
      <form class="q" id="catform">
        <input id="catn" placeholder="새 카테고리 이름" style="flex:1 1 auto">
        <button class="btn primary" style="flex:none">추가</button></form>
      <ul class="hl two" id="catl"></ul>
      <div class="note">이름을 눌러 수정하면 기존 거래·예산·고정비에 모두 반영됩니다 · ✕ 삭제</div>
    </div>
  </details>
  <details class="sec" open>
    <summary>고정비 등록<span class="cnt" id="cfc">''')

# 3) 고정비 행: 구분 클릭 가능
rep("""    return '<div class="g4"><span class="cat">'+esc(f.l)+'</span>'+""",
    """    return '<div class="g4"><button class="cat" data-fc="'+i+'" style="cursor:pointer">'+esc(f.l)+'</button>'+""")

# 4) JS: 카테고리 관리
rep("$('migBtn').onclick=function(){migShow()};", '''$('migBtn').onclick=function(){migShow()};
/* ===== 카테고리 관리 ===== */
var CK='변동비';
function catMgr(){
  var fx2=CK==='고정비',list=fx2?fixc():vars();
  [].forEach.call($('catk').children,function(x){x.setAttribute('aria-pressed',x.dataset.ck===CK)});
  $('catl').innerHTML=list.map(function(c){var i=CATS.indexOf(c),
    n=TX.filter(function(t){return t.c===c.l}).length;
    return '<li><span class="cat'+(fx2?'':' on')+'">'+(fx2?'고정':'변동')+'</span>'+
      '<button class="nm" data-cn="'+i+'">'+esc(c.l)+' <span class="sub">거래 '+n+'건</span></button>'+
      '<button class="act" data-cd="'+i+'">✕</button></li>'}).join('')||'<li class="empty">없습니다</li>';
  $('catc').textContent=list.length+'개';
  $('fxc').innerHTML=fixc().map(function(c){return '<option>'+c.l+'</option>'}).join('');
}
function renameCat(i,nn){
  var c=CATS[i],old=c.l;nn=String(nn||'').trim();
  if(!nn||nn===old)return;
  if(CATS.some(function(x){return x.l===nn})){toast('"'+nn+'" 이름이 이미 있습니다');return}
  c.l=nn;var jobs=[saveCat(c)];
  TX.forEach(function(t){if(t.c===old){t.c=nn;jobs.push(saveTx(t))}});
  Object.keys(BUD).forEach(function(k){var p=k.split('|');
    if(p[1]===old){var v=BUD[k];delete BUD[k];jobs.push(fsDel('budgets',p[0]+'_'+old));jobs.push(saveBud(p[0],nn,v))}});
  FIXED.forEach(function(f){if(f.l===old){f.l=nn;jobs.push(saveFix(f))}});
  INS.forEach(function(x){if(x.c===old){x.c=nn;jobs.push(saveIns(x))}});
  BUY.forEach(function(x){if(x.c===old){x.c=nn;jobs.push(saveShop(x,'TO_BUY'))}});
  STK.forEach(function(x){if(x.c===old){x.c=nn;jobs.push(saveShop(x,'IN_STOCK'))}});
  Promise.all(jobs).then(function(){render();toast('"'+old+'" → "'+nn+'" ('+jobs.length+'건 반영)')})}
function delCat(i){
  var c=CATS[i],n=TX.filter(function(t){return t.c===c.l}).length,
    fi=FIXED.filter(function(f){return f.l===c.l}).length;
  if(c.l==='기타'){toast('기타는 삭제할 수 없습니다');return}
  var msg='"'+c.l+'" 카테고리를 삭제하시겠습니까?';
  if(n)msg+='\\n\\n거래 '+n+'건이 기타(변동비)로 이동합니다.'+(c.f?'\\n주의: 고정비 거래가 변동비로 바뀝니다.':'');
  if(fi)msg+='\\n등록된 고정비 항목 '+fi+'건도 삭제됩니다.';
  if(!confirm(msg))return;
  var jobs=[];
  TX.forEach(function(t){if(t.c===c.l){t.c='기타';jobs.push(saveTx(t))}});
  Object.keys(BUD).forEach(function(k){var p=k.split('|');
    if(p[1]===c.l){delete BUD[k];jobs.push(fsDel('budgets',p[0]+'_'+c.l))}});
  for(var x=FIXED.length-1;x>=0;x--)if(FIXED[x].l===c.l){
    if(FIXED[x].id)jobs.push(fsDel('fixedItems',FIXED[x].id));FIXED.splice(x,1)}
  jobs.push(fsDel('categories',c.k||c.l));CATS.splice(i,1);
  Promise.all(jobs).then(function(){render();toast('"'+c.l+'" 삭제 ('+jobs.length+'건 반영)')})}
$('catform').onsubmit=function(e){e.preventDefault();
  var n=($('catn').value||'').trim();if(!n)return;
  if(CATS.some(function(c){return c.l===n})){toast('이미 있는 이름입니다');return}
  var c={k:'cat_'+Date.now(),l:n,f:CK==='고정비'?1:0,color:'#7A93C4'};
  CATS.push(c);saveCat(c);$('catn').value='';render();
  toast(CK+' 카테고리 "'+n+'" 추가')};
document.addEventListener('click',function(e){
  var k=e.target.closest('[data-ck]');if(k){CK=k.dataset.ck;catMgr();return}
  var cn=e.target.closest('[data-cn]');if(cn){var i=+cn.dataset.cn;
    var v=prompt('카테고리 이름 수정',CATS[i].l);if(v!=null)renameCat(i,v);return}
  var cd=e.target.closest('[data-cd]');if(cd){delCat(+cd.dataset.cd);return}
  var fc=e.target.closest('[data-fc]');if(fc){var j=+fc.dataset.fc,o=fixc().map(function(c){return c.l});
    var r=prompt('구분 선택 (번호 또는 이름)\\n'+o.map(function(x,n2){return (n2+1)+'. '+x}).join('\\n'),FIXED[j].l);
    if(r==null)return;r=String(r).trim();
    var pick=/^\\d+$/.test(r)?o[+r-1]:(o.indexOf(r)>=0?r:null);
    if(!pick){toast('목록에 없는 구분입니다');return}
    FIXED[j].l=pick;saveFix(FIXED[j]);cfgf();return}
});
''')
# 5) 고정비 추가: 카테고리 분리
rep("""$('fxform').onsubmit=function(e){e.preventDefault();if(!$('fxn').value)return;
  var f={l:$('fxn').value,n:$('fxn').value,a:+$('fxa').value||0,d:+$('fxd').value||1};""",
"""$('fxform').onsubmit=function(e){e.preventDefault();if(!$('fxn').value)return;
  var f={l:$('fxc').value||'기타',n:$('fxn').value,a:+$('fxa').value||0,d:+$('fxd').value||1};""")
# 6) render 에 catMgr 추가
rep("ins();doSearch();recs();cfgf();","ins();doSearch();recs();cfgf();catMgr();")
io.open('index.html','w',encoding='utf-8').write(s)
print('ok')
