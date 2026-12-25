(() => {
 const KEY='otunion.documentRegister.demo.v1';
 const statuses=['Ноорог','Бүртгэгдсэн','Хариу хүлээж буй','Шийдвэрлэсэн','Архивласан'];
 const $=id=>document.getElementById(id);
 let rows=[];
 try{const saved=JSON.parse(localStorage.getItem(KEY)||'[]');rows=Array.isArray(saved)?saved:[]}catch{rows=[]}
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const persist=()=>localStorage.setItem(KEY,JSON.stringify(rows));
 const nextNo=()=>{const year=new Date().getFullYear();const seq=rows.filter(x=>String(x.number).startsWith('OT-'+year+'-')).length+1;return 'OT-'+year+'-'+String(seq).padStart(4,'0')};
 function render(){
  const q=$('search').value.trim().toLocaleLowerCase('mn'),f=$('filterStatus').value;
  const shown=rows.filter(r=>(!f||r.status===f)&&(!q||[r.number,r.title,r.party,r.type,r.owner].join(' ').toLocaleLowerCase('mn').includes(q))).sort((a,b)=>b.createdAt-a.createdAt);
  $('totalCount').textContent=rows.length;$('openCount').textContent=rows.filter(r=>!['Шийдвэрлэсэн','Архивласан'].includes(r.status)).length;$('doneCount').textContent=rows.filter(r=>r.status==='Шийдвэрлэсэн').length;
  $('records').innerHTML=shown.length?shown.map(r=>'<article class="docitem"><div class="docitem-top"><div><strong>'+esc(r.number)+' · '+esc(r.title)+'</strong><br><small>'+esc(r.type)+' · '+esc(r.docDate)+'</small></div><select data-id="'+esc(r.id)+'" aria-label="Төлөв өөрчлөх">'+statuses.map(s=>'<option '+(s===r.status?'selected':'')+'>'+s+'</option>').join('')+'</select></div><div class="docmeta"><span>Харилцагч: '+esc(r.party||'—')+'</span><span>Хариуцах: '+esc(r.owner||'—')+'</span><span>Хугацаа: '+esc(r.dueDate||'—')+'</span></div>'+(r.summary?'<small>'+esc(r.summary)+'</small>':'')+'</article>').join(''):'<div class="docempty">Одоогоор бүртгэл алга. Баруун талын маягтаар эхний баримтаа бүртгэнэ үү.</div>';
 }
 $('docForm').addEventListener('submit',e=>{e.preventDefault();const d=new FormData(e.currentTarget);const title=String(d.get('title')||'').trim();if(!title)return;rows.push({id:crypto.randomUUID?crypto.randomUUID():String(Date.now()),number:nextNo(),type:d.get('type'),title,party:String(d.get('party')||'').trim(),docDate:d.get('docDate'),owner:String(d.get('owner')||'').trim(),dueDate:d.get('dueDate'),summary:String(d.get('summary')||'').trim(),status:'Бүртгэгдсэн',createdAt:Date.now()});persist();e.currentTarget.reset();render();});
 $('records').addEventListener('change',e=>{if(!e.target.matches('select[data-id]'))return;const row=rows.find(r=>r.id===e.target.dataset.id);if(row){row.status=e.target.value;persist();render();}});
 $('search').addEventListener('input',render);$('filterStatus').addEventListener('change',render);render();
})();