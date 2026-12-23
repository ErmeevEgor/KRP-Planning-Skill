/** @OnlyCurrentDoc */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('КРП')
    .addItem('Проверить параметры', 'showKrp').addToUi();
}
function showKrp() {
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(`
<style>
body{font:15px/1.5 Arial;color:#153447;margin:20px} header,footer{display:flex;gap:8px;align-items:center}
select{max-width:100%;width:100%;padding:8px}article{background:#edf6f6;padding:14px;margin:12px 0}
input,button{padding:10px;border:1px solid #aacaca;border-radius:6px;font:inherit}
input{width:160px;background:#fff2c7}button{background:white;cursor:pointer}
#apply{background:#086961;color:white}#msg{color:#994415;min-height:24px}h3{margin:0}
</style>
<select id="list"></select>
<article><h3 id="title"></h3><p id="help"></p><strong id="values"></strong></article>
<label>Новое значение <input id="entry"></label> <button id="apply">Применить</button>
<p id="msg" role="status"></p>
<footer><button id="prev">Назад</button><button id="next">Далее</button>
<button id="keep">Оставить как есть</button><button id="reset">Вернуть базу</button></footer>
<p>«Далее» пропускает строку без записи. «Оставить как есть» отмечает просмотр. «Вернуть базу» снимает применение и сохраняет черновик.</p>
<script>
const el=id=>document.getElementById(id);
let items=[],pos=0;
function busy(v){document.querySelectorAll('button,input,select').forEach(e=>e.disabled=v)}
function draw(i){
 pos=(i+items.length)%items.length; const x=items[pos];
 el('list').selectedIndex=pos; el('title').textContent=x.name;
 el('help').textContent=x.help;
 el('values').textContent='Исходное: '+x.base+'   /   В расчёте: '+x.active+'   /   '+x.status;
 el('entry').value=x.draft; el('entry').placeholder=x.hint;
 el('msg').textContent=x.hint+' • '+(x.checked?'просмотрено':'не просмотрено');
}
function loaded(data){
 items=data;el('list').replaceChildren(...items.map((x,i)=>new Option((i+1)+' / '+items.length+'   '+x.group+' · '+x.name,i)));
 busy(false);draw(pos);
}
function fail(e){busy(false);el('msg').textContent=e.message}
function save(action){
 const x=items[pos];busy(true);
 google.script.run.withFailureHandler(fail).withSuccessHandler(data=>{
 if(action==='keep')pos++;loaded(data);
 }).krpSave(x.row,x.version,action,el('entry').value);
}
el('list').onchange=e=>draw(+e.target.value);
el('prev').onclick=()=>draw(pos-1);el('next').onclick=()=>draw(pos+1);
for(const id of ['apply','keep','reset'])el(id).onclick=()=>save(id);
busy(true);google.script.run.withSuccessHandler(loaded).withFailureHandler(fail).krpRows();
</script>`).setWidth(670).setHeight(510),'Мастер КРП');
}
function krpRows() {
  const sh=SpreadsheetApp.getActive().getSheetByName('Мастер КРП');
  if(!sh) throw Error('Нет листа «Мастер КРП». Сначала сформируйте КРП.');
  const range=sh.getRange(1,1,sh.getLastRow(),8);
  const a=range.getDisplayValues(), v=range.getValues(), formats=range.getNumberFormats();
  if(a[3][6]!=='Применить'||a[3][7]!=='Просмотрено') throw Error('Нужен мастер версии 2.2.');
  let group='',items=[];
  a.forEach((r,i)=>{
    if(/^\d+\s*\/\s*\d+/.test(r[0])) group=r[0];
    if(typeof v[i][6]!=='boolean'||typeof v[i][7]!=='boolean')return;
    const hint=formats[i][2].includes('%')?'Процент, например 10%':/yy/i.test(formats[i][2])?'Дата ДД.ММ.ГГГГ':'Число, например 1,5';
    items.push({row:i+1,name:r[0],base:r[1],draft:r[2],active:r[3],help:r[4],status:r[5],
      checked:v[i][7],group,hint,version:JSON.stringify(v[i])});
  });
  if(!items.length)throw Error('Нет строк с двумя флажками.');
  return items;
}
function krpParse_(s,hint) {
  s=String(s).trim().replace(/\s/g,'');
  if(hint.startsWith('Дата')){
    if(!/^\d{2}\.\d{2}\.\d{4}$/.test(s))throw Error(hint);
    const [d,m,y]=s.split('.').map(Number), t=new Date(Date.UTC(y,m-1,d));
    if(t.getUTCDate()!==d||t.getUTCMonth()!==m-1||y<1900)throw Error(hint);
    return t.getTime()/86400000+25569;
  }
  const pct=hint.startsWith('Процент');
  if(pct!==s.endsWith('%')||!/^\d+([.,]\d+)?%?$/.test(s))throw Error(hint);
  const n=Number(s.replace('%','').replace(',','.'))/(pct?100:1);
  if(!Number.isFinite(n)||(pct&&n>1))throw Error(hint);
  return n;
}
function krpSave(row,version,action,input) {
  const lock=LockService.getDocumentLock();
  lock.waitLock(5000);
  try{
    const x=krpRows().find(t=>t.row===row);
    if(!x||x.version!==version)throw Error('Данные изменились. Откройте мастер заново.');
    const sh=SpreadsheetApp.getActive().getSheetByName('Мастер КРП');
    const flag=sh.getRange(row,7);
    if(action==='apply'){
      const n=krpParse_(input,x.hint);
      sh.getRange(row,3).setValue(n);
      SpreadsheetApp.flush();
      flag.setValue(true);
    }else if(action==='reset')flag.setValue(false);
    else if(action!=='keep')throw Error('Неизвестная команда');
    sh.getRange(row,8).setValue(true);
    SpreadsheetApp.flush();
    return krpRows();
  }finally{lock.releaseLock()}
}
