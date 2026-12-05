# -*- coding: utf-8 -*-
import io
s=io.open('index.html',encoding='utf-8').read()
def rep(a,b):
    global s
    assert a in s,'MISSING '+a[:60]
    s=s.replace(a,b,1)

# 버튼 + 파일 입력
rep('<button class="btn small" id="xlsBtn">엑셀</button>',
    '<button class="btn small" id="xlsBtn">엑셀</button>'
    '<button class="btn small" id="upBtn">업로드</button>'
    '<input type="file" id="upFile" accept=".json,application/json" style="display:none">')
# 모바일에서 헤더 버튼 축약
rep('  .brand h1{font-size:1.24rem}',
    '''  .brand h1{font-size:1.24rem}
  .brand .top{gap:4px}
  .brand .top .btn.small{padding:4px 7px;font-size:.72rem}
  .syncdot{padding:4px 6px;font-size:0}
  .syncdot i{width:7px;height:7px}''')
# 업로드 다이얼로그
rep('<dialog id="migDlg">','''<dialog id="upDlg"><div class="dlg rep" style="max-height:84vh;overflow:auto">
  <h2>백업 불러오기<button class="btn small x" onclick="upDlg.close()">닫기</button></h2>
  <div id="upb"></div>
</div></dialog>
<dialog id="migDlg">''')
# 업로드 로직
rep("$('migBtn').onclick=function(){migShow()};", '''$('migBtn').onclick=function(){migShow()};
/* ===== 백업 불러오기 ===== */
var UPD=null;
$('upBtn').onclick=function(){$('upFile').value='';$('upFile').click()};
$('upFile').onchange=function(e){
  var f=e.target.files&&e.target.files[0];if(!f)return;
  var rd=new FileReader();
  rd.onload=function(){try{upShow(JSON.parse(rd.result),f.name)}
    catch(err){toast('JSON을 읽지 못했습니다')}};
  rd.readAsText(f,'utf-8')};
function upParse(j){
  var d=j&&j.data?j.data:j||{},o={tx:[],cats:[],bud:{},fix:[],ins:[],buy:[],stk:[],notes:[],set:null};
  (d.transactions||[]).forEach(function(t){if(t&&(t.amount!=null))o.tx.push(toTx(t))});
  (d.categories||[]).forEach(function(c){if(!c)return;
    o.cats.push({k:c.key||c.k||c.label||c.l,l:c.label||c.l,f:!!(c.isFixed||c.f),color:c.color})});
  if(Array.isArray(d.budgets))d.budgets.forEach(function(b){
    if(b&&b.month&&b.category)o.bud[b.month+'|'+b.category]=+b.limit||0});
  else if(d.budgets&&typeof d.budgets==='object')for(var k in d.budgets)o.bud[k]=+d.budgets[k]||0;
  (d.fixedItems||[]).forEach(function(f){o.fix.push({id:f.id,l:f.category||f.l,n:f.name||f.n||f.category,a:+(f.amount||f.a)||0,d:+(f.day||f.d)||1})});
  (d.installments||[]).forEach(function(x){o.ins.push({id:x.id,m:x.merchant||x.m,c:x.category||x.c,
    n:+(x.months||x.n)||1,seq:+x.seq||0,mo:+(x.monthly||x.mo)||0,memo:x.memo||'',day:+(x.billingDay||x.day)||3,sm:x.startMonth||x.sm||''})});
  (d.shoppingItems||[]).forEach(function(x){var it={id:x.id,n:x.name,c:x.category||'기타',
    p:+x.price||0,q:x.quantity||x.qty||'1개',pd:x.purchaseDate||null};
    (x.status==='IN_STOCK'?o.stk:o.buy).push(it)});
  (d.shopping||[]).forEach(function(x){o.buy.push({id:x.id,n:x.n||x.name,c:x.c||'기타',p:+(x.p||x.price)||0,q:x.q||'1개',r:x.r})});
  (d.stock||[]).forEach(function(x){o.stk.push({id:x.id,n:x.n||x.name,c:x.c||'기타',p:+(x.p||0),q:x.q||'1개',pd:x.pd})});
  (d.notes||[]).forEach(function(m){o.notes.push({id:m.id,d:m.date||m.d,t:m.title||m.t,s:m.source||m.s,st:m.status||m.st||'해볼 것'})});
  if(d.settings)o.set=d.settings;
  if(!o.set&&Array.isArray(d.incomes)&&d.incomes.length){var inc={};
    d.incomes.forEach(function(x){if(x.category==='급여'&&x.month)inc[x.month]=+x.amount||0});
    if(Object.keys(inc).length)o.set={income:inc}}
  return o}
function upShow(j,name){
  UPD=upParse(j);var o=UPD,h='';
  function row(t,n,d){return '<div class="rpr"><span>'+t+'</span><span class="a">'+n+'</span><span class="p">'+(d||'')+'</span></div>'}
  var dup=0;o.tx.forEach(function(t){if(TX.some(function(x){return String(x.id)===String(t.id)}))dup++});
  h+='<h4>'+esc(name)+'<span class="s">'+(j.exportedAt?String(j.exportedAt).slice(0,10):'날짜 없음')+'</span></h4>';
  h+=row('거래내역',o.tx.length+'건',dup?'중복 '+dup+'건':'전부 신규');
  h+=row('카테고리',o.cats.length+'개','');
  h+=row('예산',Object.keys(o.bud).length+'건','');
  h+=row('고정비 항목',o.fix.length+'건','');
  h+=row('할부',o.ins.length+'건','');
  h+=row('살 것 / 재고',o.buy.length+' / '+o.stk.length+'건','');
  h+=row('메모',o.notes.length+'건','');
  h+=row('설정',o.set?'있음':'없음',o.set&&o.set.monthlyTarget?num(o.set.monthlyTarget)+'원':'');
  var tot=o.tx.reduce(function(s2,t){return s2+t.a},0);
  h+='<div class="rpr tt"><span>거래 금액 합계</span><span class="a">'+num(tot)+'</span><span class="p"></span></div>';
  if(!o.tx.length&&!o.cats.length){h+='<div class="note">읽을 수 있는 데이터가 없습니다. 가계부 백업 파일인지 확인해 주십시오.</div>';
    $('upb').innerHTML=h;$('upDlg').showModal();return}
  h+='<div class="note"><b>병합 방식입니다.</b> 같은 id는 파일 내용으로 덮어쓰고, 파일에 없는 기존 데이터는 지우지 않습니다. 불러오기 전 상단 <b>백업</b>으로 현재 상태를 받아 두십시오.</div>'+
    '<button class="btn primary" id="upGo" style="width:100%;margin-top:12px">불러와서 병합</button>';
  $('upb').innerHTML=h;$('upDlg').showModal();
  $('upGo').onclick=upRun}
function upRun(){
  if(!UPD)return;
  if(!DB){toast('로그인 후 불러와 주십시오');return}
  var o=UPD,jobs=[];
  function put(arr,t,fn){arr.forEach(function(x){if(!x.id)x.id=nid(t);jobs.push(fn(x))})}
  o.cats.forEach(function(c){if(!CATS.some(function(x){return x.l===c.l}))CATS.push(c);jobs.push(saveCat(c))});
  o.tx.forEach(function(t){if(!t.id)t.id=nid('m');
    var ex=null;TX.forEach(function(x){if(String(x.id)===String(t.id))ex=x});
    if(ex)TX[TX.indexOf(ex)]=t;else TX.push(t);jobs.push(saveTx(t))});
  for(var k in o.bud){var p=k.split('|');if(p.length===2)jobs.push(saveBud(p[0],p[1],o.bud[k]))}
  put(o.fix,'fx',function(x){if(!FIXED.some(function(y){return y.id===x.id}))FIXED.push(x);return saveFix(x)});
  put(o.ins,'in',function(x){if(!INS.some(function(y){return y.id===x.id}))INS.push(x);return saveIns(x)});
  put(o.buy,'sh',function(x){if(!BUY.some(function(y){return y.id===x.id}))BUY.push(x);return saveShop(x,'TO_BUY')});
  put(o.stk,'sh',function(x){if(!STK.some(function(y){return y.id===x.id}))STK.push(x);return saveShop(x,'IN_STOCK')});
  put(o.notes,'nt',function(x){if(!MEMO.some(function(y){return y.id===x.id}))MEMO.push(x);return saveNote(x)});
  if(o.set){if(o.set.monthlyTarget)TARGET=+o.set.monthlyTarget;
    if(o.set.tagline)TAG=o.set.tagline;
    if(o.set.income)for(var m in o.set.income)INCOME[m]=+o.set.income[m]||0;
    jobs.push(saveSet())}
  Promise.all(jobs).then(function(){$('upDlg').close();render();
    toast('불러왔습니다 ('+jobs.length+'건 저장)')})
    .catch(function(e){console.error(e);toast('일부 항목이 저장되지 않았습니다')})}
''')
io.open('index.html','w',encoding='utf-8').write(s)
print('ok',len(s))
