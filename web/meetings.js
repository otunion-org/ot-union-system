(() => {
 const KEY='otunion.meetings.demo.v1';
 const statuses=['Товлогдсон','Хийгдсэн','Хойшилсон','Цуцалсан'];
 const $=id=>document.getElementById(id);
 let rows=[];
 try{const saved=JSON.parse(localStorage.getItem(KEY)||'[]');rows=Array.isArray(saved)?saved:[]}catch{rows=[]}
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const persist=()=>localStorage.setItem(KEY,JSON.stringify(rows));
 const nextNo=()=>{const y=new Date().getFullYear();const n=rows.filter(x=>String(x.number).startsWith('OT-H-'+y+'-')).length+1;return 'OT-H-'+y+'-'+String(n).padStart(3,'0')};
 const fmt=v=>{if(!v)return '—';const d=new Date(v);return Number.isNaN(d.getTime())?v:d.toLocaleString('mn-MN',{dateStyle:'medium',timeStyle:'short'})};
 function render(){
  const q=$('search').value.trim().toLocaleLowerCase('mn'),f=$('filter').value;
  const shown=rows.filter(r=>(!f||r.status===f)&&(!q||[r.number,r.title,r.kind,r.place,r.chair].join(' ').toLocaleLowerCase('mn').includes(q))).sort((a,b)=>new Date(a.date)-new Date(b.date));
  $('total').textContent=rows.length;$('planned').textContent=rows.filter(r=>r.status==='Товлогдсон').length;$('held').textContent=rows.filter(r=>r.status==='Хийгдсэн').length;
  $('list').innerHTML=shown.length?shown.map(r=>'<article class="meetitem"><div class="meetitem-head"><div><h3>'+esc(r.number)+' · '+esc(r.title)+'</h3><small>'+esc(r.kind)+' · '+esc(fmt(r.date))+'</small></div><select data-id="'+esc(r.id)+'" aria-label="Хурлын төлөв">'+statuses.map(s=>'<option '+(s===r.status?'selected':'')+'>'+s+'</option>').join('')+'</select></div><div class="meetmeta"><span>Байршил: '+esc(r.place||'—')+'</span><span>Даргалагч: '+esc(r.chair||'—')+'</span></div>'+(r.agenda?'<p><strong>Хэлэлцэх асуудал:</strong> '+esc(r.agenda).replace(/\n/g,'<br>')+'</p>':'')+(r.notes?'<p><strong>Тэмдэглэл:</strong> '+esc(r.notes).replace(/\n/g,'<br>')+'</p>':'')+'</article>').join(''):'<div class="meetempty">Одоогоор хурал бүртгээгүй байна. Баруун талын маягтаар эхний туршилтын хурлаа бүртгэнэ үү.</div>';
 }
 $('form').addEventListener('submit',e=>{e.preventDefault();const d=new FormData(e.currentTarget);const title=String(d.get('title')||'').trim();if(!title)return;rows.push({id:crypto.randomUUID?crypto.randomUUID():String(Date.now()),number:nextNo(),kind:d.get('kind'),title,date:d.get('date'),place:String(d.get('place')||'').trim(),chair:String(d.get('chair')||'').trim(),agenda:String(d.get('agenda')||'').trim(),notes:String(d.get('notes')||'').trim(),status:'Товлогдсон',createdAt:Date.now()});persist();e.currentTarget.reset();render();});
 $('list').addEventListener('change',e=>{if(!e.target.matches('select[data-id]'))return;const row=rows.find(r=>r.id===e.target.dataset.id);if(row){row.status=e.target.value;persist();render();}});
 $('search').addEventListener('input',render);$('filter').addEventListener('change',render);render();
})();