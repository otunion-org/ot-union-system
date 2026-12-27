const pageInfo = {
  overview: ["Ерөнхий самбар", "Үйлдвэрчний эвлэлийн үйл ажиллагааг нэг цонхноос удирдах орчин."],
  members: ["Гишүүдийн мэдээлэл", "Тусдаа гишүүнчлэлийн application-аас ирсэн мэдээллийг эрхийн дагуу харах, хайх, тайлангаар нэгтгэх модуль. Энд гишүүн шинээр бүртгэхгүй."],
  circles: ["Тойргийн удирдлага", "15 тойргийн бүтэц, удирдлагын мэдээлэл. Гишүүний тойргийн харьяаллыг тусдаа гишүүнчлэлийн application удирдана."],
  finance: ["Санхүү, татвар", "Гишүүний татвар, орлого, зарлага, төсөв болон баталгаажуулалтын модуль."],
  documents: ["Албан бичиг, архив", "Албан бичиг, хурлын тэмдэглэл, шийдвэр, гэрээ болон цахим архив."],
  meetings: ["Хурал, ирц, шийдвэр", "Хурлын тов, оролцогчдын ирц, тэмдэглэл, шийдвэр, даалгавар болон биелэлтийн тайлан."],
  agreements: ["Хамтын гэрээ", "Хамтын гэрээний заалт, хэрэгжилтийн төлөв, нотлох баримтын хяналт."],
  cases: ["Өргөдөл, гомдол", "Гишүүдийн хүсэлт, өргөдөл, гомдлын нууцлалтай бүртгэл, шийдвэрлэлтийн явц."],
  legal: ["Хууль зүйн туслалцаа, хэрэг", "Гишүүний хүсэлтээс хэрэг хаах хүртэлх 12 стандарт маягтын ажлын орчин."],
  "information-requests": ["Хамтын хэлэлцээний мэдээлэл хүсэлт", "Хөдөлмөрийн тухай хуулийн 23.1-д нийцүүлэн мэдээлэл хүсэх, хариу болон татгалзлыг бүртгэх модуль."],
  safety: ["ХАБЭА мэдээлэл", "Аюултай нөхцөл, осол, зөрчлийн мэдээлэл болон арга хэмжээний хяналт."],
  reports: ["Тайлан, шинжилгээ", "Үйл ажиллагаа, гишүүнчлэл, санхүүгийн нэгтгэсэн тайлан, үзүүлэлт."],
  "digital-id": ["Цахим үнэмлэх, QR", "OT Union Hub-аас ирсэн цахим үнэмлэх, гэрчилгээний төлөв болон QR баталгаажуулалтын мэдээллийг эрхийн дагуу харах модуль."],
  surveys: ["Санал асуулга", "Гишүүдийн санал асуулгын агуулга, оролцоо, үр дүнгийн нэгтгэлийг харах модуль."],
  community: ["Гишүүдийн оролцоо", "OT Union Hub-ийн гишүүдийн булан, оролцооны үзүүлэлт болон зөвшөөрөгдсөн агуулгын хяналт."],
  communications: ["Мэдээлэл, контент", "evlel.mn болон OT UNION-ийн мэдээллийн сувгуудын редакц, нийтлэл, контентын календарь."],
  hr: ["Хорооны хүний нөөц", "Хорооны ажилтны үүрэг, ажлын гүйцэтгэл, үнэлгээ болон сургалтын мэдээлэл."],
  integration: ["OT Union Hub холболт", "Гишүүнчлэлийн эх апптай сервер хоорондын зөвхөн унших API холболтын төлөв, синхрончлолын хяналт. Одоогоор бодит синхрончлол идэвхгүй."],
  "sector-strategy": ["Уул уурхайн салбарын 50% стратеги", "Гишүүнчлэлийн хамрах хүрээг өргөжүүлэх, гэрээт ажилтнуудын эрх ашгийг хамгаалах, салбарын хамтын ажиллагаа болон KPI хяналт."],
  "ai-center": ["AI ухаалаг туслах төв", "Хууль, хамтын гэрээ, баримт бичиг, гишүүдийн санал, тайлан шинжилгээнд зориулсан нэгдсэн AI ажлын орчин."]
};

Object.assign(pageInfo, {
 command:["Ухаалаг удирдлагын төв","Хорооны ажлын явц, хугацаа, хариуцагч, эрсдэлийн нэгдсэн хяналт."],
 compliance:["Хамтын гэрээний хэрэгжилтийн хяналт","85 заалтын биелэлт, нотлох баримт, хугацааны хяналт."],
 disputes:["Хууль зүйн хэрэг, маргааны удирдлага","Хэрэг тус бүрийн материал, шүүхийн тов, шийдвэрлэлтийн түүх."],
 safetyhub:["Уурхайчны аюулгүй байдлын мэдээллийн төв","Аюултай нөхцөл, осол, зөрчлийн мэдээлэл ба арга хэмжээний хяналт."],
 tasks:["Ухаалаг даалгавар, шийдвэрийн систем","Хурлын шийдвэрээс даалгавар үүсгэж, биелэлтийг хянах."],
 insights:["Гишүүдийн саналын ухаалаг шинжилгээ","Санал хүсэлтийг сэдэв, давтамжаар нэгтгэх."],
 signatures:["Цахим баримт бичиг, гарын үсгийн төв","Баримтын хувилбар, баталгаажуулалт, гарын үсгийн төлөв."],
 transparency:["Санхүүгийн ил тод байдлын систем","Төсөв, орлого, зарлага, баримт, аудитын мөр."],
 newsroom:["Эвлэл.мн редакцын удирдлага","Нийтлэлийн төлөвлөгөө, редакцын хяналт, календарь."],
 performance:["Ажилтны гүйцэтгэлийн үнэлгээ","Ажлын төлөвлөгөө, KPI, хагас жилийн үнэлгээ."],
 knowledge:["OT UNION AI мэдлэгийн сан","Баталгаатай баримтаас эх сурвалжтай хайлт хийх орчин."],
 circlepulse:["Тойргийн амьд ажиллагааны самбар","15 тойргийн идэвх, санал, хурал, асуудлын тайлан."]
});

const navButtons = [...document.querySelectorAll("[data-view]")];
const content = document.querySelector(".content");
const initialContent = content.innerHTML;

function animateWorkspace() {
  content.classList.remove("is-entering");
  void content.offsetWidth;
  content.classList.add("is-entering");
}

function renderMembersWorkspace(section) {
  const wrap=document.createElement('div'); wrap.className='members-workspace';
  wrap.innerHTML='<div class="members-notice"><strong>Зөвхөн унших горим</strong><span>Гишүүн элсүүлэх, хувийн мэдээлэл засах, төлөв болон тойрог өөрчлөх үйлдэл энэ системд байхгүй. Эх мэдээлэл OT Union Hub-д хадгалагдана.</span></div>'+
  '<section class="members-connection"><h3>Серверийн холболт</h3><label>API үндсэн хаяг<input class="members-api" type="url" value="https://ot-union-system.onrender.com/api/v1" placeholder="https://серверийн-хаяг/api/v1"></label><label>Нэвтрэх токен<input class="members-token" type="password" autocomplete="off" placeholder="Зөвшөөрөгдсөн access token"></label><div class="members-actions"><button type="button" class="members-connect">Холболт шалгах</button><span class="members-state" role="status">Токен оруулаагүй · холболт хийгдээгүй</span></div><small>Токен зөвхөн энэ хуудасны санах ойд хадгалагдана. Чат болон бусад хүнд илгээж болохгүй.</small></section>'+
  '<section class="members-panel"><div class="members-toolbar"><label>Гишүүний дугаараар хайх<input class="members-query" type="search" maxlength="50" placeholder="Гишүүний дугаар"></label><label>Гишүүнчлэлийн төлөв<select class="members-status"><option value="">Бүх төлөв</option><option value="active">Идэвхтэй</option><option value="pending">Хүлээгдэж буй</option><option value="inactive">Идэвхгүй</option></select></label><label>Тойргийн ID<input class="members-circle" type="text" placeholder="UUID"></label><button type="button" class="members-search">Хайх</button></div><div class="members-result-head"><h3>Гишүүдийн жагсаалт</h3><span class="members-count">0 бүртгэл</span></div><div class="members-feedback" role="status">Эхлээд серверийн холболтыг шалгана уу.</div><div class="members-table-wrap"><table class="members-table"><thead><tr><th>Гишүүний дугаар</th><th>Төлөв</th><th>Тойргийн ID</th><th>Бүртгэсэн огноо</th></tr></thead><tbody class="members-rows"></tbody></table></div><div class="members-pagination"><button type="button" class="members-prev" disabled>Өмнөх</button><span class="members-page">1-р хуудас</span><button type="button" class="members-next" disabled>Дараах</button></div></section>'+
  '<section class="members-detail members-panel" hidden><div class="members-result-head"><h3>Гишүүний дэлгэрэнгүй</h3><button type="button" class="members-detail-close">Хаах</button></div><pre class="members-detail-body"></pre></section>';
  section.append(wrap); let token='',page=0,connected=false,busy=false; const $=s=>wrap.querySelector(s);
  const esc=v=>String(v??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const api=()=>$('.members-api').value.trim().replace(/\/+$/,'');
  const message=(s,bad=false)=>{$('.members-feedback').textContent=s;$('.members-feedback').classList.toggle('is-error',bad);};
  async function request(path){const r=await fetch(api()+path,{headers:{Accept:'application/json',Authorization:'Bearer '+token}});if(!r.ok){let d='HTTP '+r.status;try{const j=await r.json();if(j.detail)d=j.detail;}catch{}throw new Error(d);}return r.json();}
  async function load(){if(!connected||busy)return;busy=true;$('.members-search').disabled=true;message('Мэдээлэл татаж байна…');try{const p=new URLSearchParams({offset:String(page*50),limit:'50'});const q=$('.members-query').value.trim(),s=$('.members-status').value,c=$('.members-circle').value.trim();if(q)p.set('q',q);if(s)p.set('status',s);if(c)p.set('circle_id',c);const rows=await request('/members?'+p.toString());if(!Array.isArray(rows))throw new Error('API жагсаалтын буруу бүтэц буцаалаа.');$('.members-count').textContent=rows.length+' бүртгэл';$('.members-rows').innerHTML=rows.length?rows.map(r=>'<tr data-id="'+esc(r.id)+'" tabindex="0"><td>'+esc(r.membership_number)+'</td><td>'+esc(r.status)+'</td><td>'+esc(r.circle_id||'—')+'</td><td>'+esc(r.created_at?new Date(r.created_at).toLocaleDateString('mn-MN'):'—')+'</td></tr>').join(''):'<tr><td colspan="4" class="members-empty">Хайлтын нөхцөлд тохирох бүртгэл алга.</td></tr>';$('.members-page').textContent=(page+1)+'-р хуудас';$('.members-prev').disabled=page===0;$('.members-next').disabled=rows.length<50;message(rows.length?'Мэдээллийг хамгаалалттай API-аас уншлаа.':'Одоогоор харагдах бүртгэл алга.');wrap.querySelectorAll('tr[data-id]').forEach(row=>{const open=()=>detail(row.dataset.id);row.addEventListener('click',open);row.addEventListener('keydown',e=>{if(e.key==='Enter')open();});});}catch(e){$('.members-rows').innerHTML='';$('.members-count').textContent='—';message('Мэдээлэл татаж чадсангүй: '+e.message,true);}finally{busy=false;$('.members-search').disabled=false;}}
  async function detail(id){try{const r=await request('/members/'+encodeURIComponent(id));$('.members-detail-body').textContent=JSON.stringify(r,null,2);$('.members-detail').hidden=false;}catch(e){message('Дэлгэрэнгүй мэдээлэл уншиж чадсангүй: '+e.message,true);}}
  $('.members-connect').addEventListener('click',async()=>{const t=$('.members-token').value.trim();if(!api()||!t){message('API хаяг болон эрх бүхий токен шаардлагатай.',true);return;}token=t;$('.members-connect').disabled=true;try{await request('/status');connected=true;$('.members-state').textContent='API холболт амжилттай · members:read эрх жагсаалт татах үед шалгагдана';page=0;await load();}catch(e){connected=false;token='';$('.members-state').textContent='Холболт амжилтгүй';message('Серверийн холболт амжилтгүй: '+e.message,true);}finally{$('.members-connect').disabled=false;}});
  $('.members-search').addEventListener('click',()=>{page=0;load();});$('.members-query').addEventListener('keydown',e=>{if(e.key==='Enter'){page=0;load();}});$('.members-prev').addEventListener('click',()=>{if(page>0){page--;load();}});$('.members-next').addEventListener('click',()=>{page++;load();});$('.members-detail-close').addEventListener('click',()=>{$('.members-detail').hidden=true;});
}

function renderCollectiveAgreementWorkspace(section) {
  const root=document.createElement("div"); root.className="agreement-workspace";
  root.innerHTML=[
    '<div class="notice"><span class="notice-symbol">i</span><div><strong>Хамтын гэрээний нэгдсэн бүртгэл</strong><p>Энэ модуль үндсэн системийн backend API-тай ажиллана. Эх PDF-ийн эх бичвэрийг баталгаажуулахаас өмнө заалтын агуулгыг албан ёсны гэж тэмдэглэхгүй.</p></div></div>',
    '<section class="panel" style="margin:16px 0;padding:18px"><h3>Серверийн холболт</h3><label>API үндсэн хаяг<input class="agreement-api" type="url" autocomplete="url"></label><label>Нэвтрэх эрхийн токен<input class="agreement-token" type="password" autocomplete="off" placeholder="Зөвшөөрөгдсөн access token"></label><button type="button" class="agreement-connect">Холболт шалгах</button><span class="agreement-status" role="status">Холболт хийгдээгүй</span><small>Токен зөвхөн энэ дэлгэцийн санах ойд хадгалагдана. Чат болон бусад хүнд илгээж болохгүй.</small></section>',
    '<section class="panel agreement-import-panel" style="margin:16px 0;padding:18px"><div class="panel-heading"><div><h3>Эх гэрээний 85 заалтыг оруулах</h3><p>Эх PDF-ийн checksum-тай ноорог өгөгдлийг эрхтэй хэрэглэгч API-д нэг удаа оруулна.</p></div></div><p class="agreement-import-warning">85 заалт бүгд эх бичвэрийн нүдээр тулгалт хүлээж байна. Импорт нь эхийг батлахгүй, хэрэгжилтийн үнэлгээ үүсгэхгүй.</p><button type="button" class="agreement-import-draft" hidden>85 заалтын ноорог импортлох</button><span class="agreement-import-result" role="status"></span></section>',
    '<section class="panel" style="margin:16px 0;padding:18px"><div class="panel-heading"><div><h3>Гэрээний хувилбар</h3><p>2025–2027 оны хамтын гэрээ</p></div></div><div class="agreement-version-list">Эхлээд API-д холбогдоно уу.</div><form class="agreement-version-form" hidden><label>Гэрээний нэр<input name="title" required maxlength="240" value="Оюу толгой компанийн 2025–2027 оны хамтын гэрээ"></label><label>Хүчинтэй эхлэх огноо<input name="term_start" type="date" required value="2025-01-01"></label><label>Хүчинтэй дуусах огноо<input name="term_end" type="date" required value="2027-12-31"></label><label>Байгуулсан огноо<input name="signed_at" type="date" value="2024-11-21"></label><label>Эх PDF SHA-256<input name="source_sha256" minlength="64" maxlength="64" value="c922ac2da5268ae874d35fd4d14b5eac15b84b66e27e613d3aad56916bd3c5aa" required></label><button type="submit">Гэрээний хувилбар бүртгэх</button></form></section>',
    '<section class="panel" style="margin:16px 0;padding:18px"><div class="panel-heading"><div><h3>Бүлэг, заалтын бүртгэл</h3><p>Зөвхөн эх хувьтай тулгаж шалгасан мэдээллийг баталгаажуулна.</p></div></div><div class="agreement-selected">Гэрээ сонгоогүй</div><div class="agreement-chapter-list"></div><form class="agreement-chapter-form" hidden><h4>Бүлэг нэмэх</h4><label>Бүлгийн дугаар<input name="chapter_number" type="number" min="1" max="20" required></label><label>Бүлгийн нэр<input name="title_mn" required maxlength="300"></label><button type="submit">Бүлэг хадгалах</button></form><form class="agreement-clause-form" hidden><h4>Заалт нэмэх</h4><label>Бүлэг<select name="chapter_id" required></select></label><label>Заалтын дугаар<input name="clause_number" required pattern="[0-9]{1,2}\.[0-9]{1,3}" placeholder="Жишээ: 1.1"></label><label>Заалтын эх бичвэр<textarea name="text_mn" rows="5" required maxlength="12000"></textarea></label><label>Эх PDF хуудас — эхлэх<input name="source_page_start" type="number" min="1"></label><label>Эх PDF хуудас — дуусах<input name="source_page_end" type="number" min="1"></label><button type="submit">Заалт хадгалах</button></form><div class="agreement-clause-list"></div>
<section class="agreement-followup" hidden style="margin-top:18px;border-top:1px solid #ddd;padding-top:16px">
<h4 class="agreement-followup-title">Заалтын хэрэгжилтийн бүртгэл</h4>
<form class="agreement-obligation-form"><h4>Үүрэг, хариуцагч</h4>
<label>Хариуцах тал<select name="responsible_party"><option value="employer">Ажил олгогч</option><option value="union">ҮЭ</option><option value="joint">Хамтарсан</option><option value="employee">Ажилтан</option><option value="other">Бусад</option></select></label>
<label>Хариуцах нэгж<input name="responsible_unit" maxlength="160"></label><label>Үүргийн агуулга<textarea name="obligation_summary" required maxlength="2000"></textarea></label>
<label>Хугацаа<select name="deadline_type"><option value="none">Тодорхойгүй</option><option value="fixed_date">Тогтсон огноо</option><option value="recurring">Давтамжтай</option><option value="event_triggered">Үйл явдлаар эхлэх</option></select></label><label>Дуусах огноо<input name="due_date" type="date"></label><button type="submit">Үүрэг хадгалах</button></form>
<form class="agreement-review-form"><h4>Хэрэгжилтийн үнэлгээ</h4><label>Төлөв<select name="implementation_status"><option value="not_assessed">Үнэлээгүй</option><option value="in_progress">Хэрэгжиж байгаа</option><option value="implemented">Бүрэн хэрэгжсэн</option><option value="partially_implemented">Хэсэгчлэн хэрэгжсэн</option><option value="not_implemented">Хэрэгжээгүй</option><option value="disputed">Маргаантай</option><option value="evidence_missing">Нотлох баримт дутуу</option></select></label>
<label>Эхлэх огноо<input name="review_period_start" type="date"></label><label>Дуусах огноо<input name="review_period_end" type="date"></label><label>ҮЭ-ийн үнэлгээ<textarea name="union_assessment" required maxlength="5000"></textarea></label><label>Ажил олгогчийн тайлбар<textarea name="employer_response" maxlength="5000"></textarea></label><button type="submit">Үнэлгээ бүртгэх</button></form>
<form class="agreement-evidence-form"><h4>Нотлох баримт холбох</h4><label>Баримтын бүртгэлийн UUID<input name="document_id" required></label><label>Төрөл<select name="evidence_type"><option value="letter">Албан бичиг</option><option value="minutes">Хурлын тэмдэглэл</option><option value="report">Тайлан</option><option value="decision">Шийдвэр</option><option value="other">Бусад</option></select></label><label>Тайлбар<input name="description" maxlength="1000"></label><button type="submit">Нотлох баримт холбох</button></form><div class="agreement-obligation-list"></div><div class="agreement-review-list"></div></section></section>'
  ].join("");
  section.append(root);
  const $=s=>root.querySelector(s); let token="",selected=null,chapters=[],clauses=[];
  const api=()=>{const value=($(".agreement-api").value.trim()||window.OT_UNION_CONFIG?.apiBase||"").trim();if(!value)throw new Error("Нэг origin-ийн хамгаалагдсан API/BFF холболт хараахан тохируулагдаагүй байна.");if(!value.startsWith("/")||value.startsWith("//")||value.includes("\\"))throw new Error("API хаяг нь зөвхөн үндсэн вебийн same-origin зам байх ёстой (жишээ: /api/v1).");return value.replace(/\/+$/,"");};
  const status=(s,bad=false)=>{$(".agreement-status").textContent=s;$(".agreement-status").style.color=bad?"#b42318":"#176b45";};
  async function req(path,options={}) {
    const headers={"Accept":"application/json",...(options.body?{"Content-Type":"application/json"}:{}),...(options.headers||{}),Authorization:"Bearer "+token};
    const response=await fetch(api()+path,{...options,headers});
    if(!response.ok){let msg="API алдаа ("+response.status+")";try{const body=await response.json();msg=body.detail||msg;}catch{}throw new Error(msg);}
    if(response.status===204)return null; return response.json();
  }
  function esc(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
  async function loadAgreements(){
    const rows=await req("/collective-agreements");
    $(".agreement-version-list").innerHTML=rows.length?rows.map(x=>'<button type="button" class="agreement-version" data-id="'+esc(x.id)+'">'+esc(x.title)+' · '+esc(x.term_start)+' — '+esc(x.term_end)+' · '+esc(x.source_review_status)+'</button>').join(""):"<p>Гэрээний хувилбар бүртгэгдээгүй байна.</p>";
    $(".agreement-version-form").hidden=rows.length>0;
    root.querySelectorAll(".agreement-version").forEach(b=>b.addEventListener("click",()=>selectAgreement(b.dataset.id)));
    if(rows.length&&!selected)await selectAgreement(rows[0].id);
  }
  async function selectAgreement(id){
    selected=id; [chapters,clauses]=await Promise.all([req("/collective-agreements/"+id+"/chapters"),req("/collective-agreements/"+id+"/clauses")]);
    $(".agreement-selected").textContent="Сонгосон гэрээ · "+id;
    $(".agreement-chapter-form").hidden=false; $(".agreement-clause-form").hidden=false;
    $(".agreement-clause-form select").innerHTML=chapters.map(c=>'<option value="'+esc(c.id)+'">'+esc(c.chapter_number)+". "+esc(c.title_mn)+'</option>').join("");
    $(".agreement-chapter-list").innerHTML=chapters.map(c=>'<button type="button" class="agreement-chapter" data-id="'+esc(c.id)+'">Бүлэг '+esc(c.chapter_number)+": "+esc(c.title_mn)+'</button>').join("")||"<p>Бүлэг бүртгээгүй байна.</p>";
    $(".agreement-clause-list").innerHTML=clauses.map(c=>'<article class="agreement-clause" style="border-top:1px solid #ddd;padding:12px 0"><b>'+esc(c.clause_number)+' · '+esc(c.source_review_status)+'</b><p>'+esc(c.text_mn)+'</p><small>Эх PDF: '+esc(c.source_page_start||"—")+'–'+esc(c.source_page_end||"—")+'</small><p><button type="button" class="agreement-select-clause" data-id="'+esc(c.id)+'">Хэрэгжилт бүртгэх</button></p></article>').join("")||"<p>Заалтын эх бичвэр хараахан бүртгэгдээгүй байна.</p>";
    root.querySelectorAll(".agreement-select-clause").forEach(b=>b.addEventListener("click",()=>selectClause(b.dataset.id)));
  }
  let selectedClause=null,lastReview=null,lastReviewClause=null;
  async function selectClause(id){
    selectedClause=id;$(".agreement-followup").hidden=false;
    const clause=clauses.find(x=>x.id===id);$(".agreement-followup-title").textContent="Заалт "+(clause?.clause_number||"")+" · хэрэгжилтийн бүртгэл";
    try{
      const [obligations,rows]=await Promise.all([req("/collective-agreements/clauses/"+id+"/obligations"),req("/collective-agreements/clauses/"+id+"/reviews")]);
      $(".agreement-obligation-list").innerHTML=obligations.length
        ? "<h4>Бүртгэсэн үүргүүд</h4>"+obligations.map(x=>"<article><b>"+esc(x.responsible_party)+" · "+esc(x.responsible_unit||"Нэгж заагаагүй")+"</b><p>"+esc(x.obligation_summary)+"</p><small>Хугацаа: "+esc(x.due_date||x.deadline_type)+"</small></article>").join("")
        : "<p>Үүрэг хараахан бүртгээгүй.</p>";
      $(".agreement-review-list").innerHTML=rows.length
        ? rows.map(x=>"<article><b>"+esc(x.implementation_status)+"</b><p>"+esc(x.union_assessment)+"</p><small>"+esc(x.reviewed_at)+"</small></article>").join("")
        : "<p>Одоогоор үнэлгээ бүртгээгүй.</p>";
    }
    catch(e){$(".agreement-review-list").textContent="Үнэлгээний түүх татаж чадсангүй: "+e.message;}
  }
  $(".agreement-obligation-form").addEventListener("submit",async e=>{e.preventDefault();if(!selectedClause)return;const d=Object.fromEntries(new FormData(e.currentTarget));if(!d.due_date)d.due_date=null;try{await req("/collective-agreements/clauses/"+selectedClause+"/obligations",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();await selectClause(selectedClause);status("Үүрэг хадгалагдаж, жагсаалт шинэчлэгдлээ.");}catch(err){status("Үүрэг хадгалж чадсангүй: "+err.message,true);}});
  $(".agreement-review-form").addEventListener("submit",async e=>{e.preventDefault();if(!selectedClause)return;const d=Object.fromEntries(new FormData(e.currentTarget));for(const k of ["review_period_start","review_period_end","employer_response"])if(!d[k])d[k]=null;try{lastReview=await req("/collective-agreements/clauses/"+selectedClause+"/reviews",{method:"POST",body:JSON.stringify(d)});lastReviewClause=selectedClause;e.currentTarget.reset();await selectClause(selectedClause);status("Хэрэгжилтийн үнэлгээ бүртгэгдлээ.");}catch(err){status("Үнэлгээ хадгалж чадсангүй: "+err.message,true);}});
  $(".agreement-evidence-form").addEventListener("submit",async e=>{e.preventDefault();if(!lastReview||lastReviewClause!==selectedClause){status("Эхлээд сонгосон заалтад шинэ үнэлгээ бүртгэсний дараа нотлох баримт холбоно.",true);return;}const d=Object.fromEntries(new FormData(e.currentTarget));try{await req("/collective-agreements/reviews/"+lastReview.id+"/evidence",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();status("Нотлох баримт үнэлгээтэй холбогдлоо.");}catch(err){status("Нотлох баримт холбож чадсангүй: "+err.message,true);}});
  $(".agreement-import-draft").addEventListener("click",async()=>{
    const button=$(".agreement-import-draft"); button.disabled=true;
    try{
      const response=await fetch("./data/collective-agreement-2025-2027-mn-review.json",{cache:"no-store",headers:{Accept:"application/json"}});
      if(!response.ok)throw new Error("Эх өгөгдлийн файл татаж чадсангүй ("+response.status+")");
      const source=await response.json();
      if(source.import_status!=="draft_not_approved"||!Array.isArray(source.clauses)||source.clauses.length!==85)throw new Error("Эх өгөгдлийн бүтэц эсвэл 85 заалтын тоо баталгаагүй байна.");
      const payload={title:source.agreement_title,term_start:source.term_start,term_end:source.term_end,signed_at:source.signed_date,source_sha256:source.source_sha256,clauses:source.clauses.map(x=>({number:x.number,chapter:x.chapter,text_mn:x.text_mn,source_page_start:x.source_page_start,source_page_end:x.source_page_end}))};
      const result=await req("/collective-agreements/import-draft",{method:"POST",body:JSON.stringify(payload)});
      await loadAgreements();
      $(".agreement-import-result").textContent=(result.already_imported?"Өмнө нь импортлогдсон":"Амжилттай импортоллоо")+": "+result.chapter_count+" бүлэг, "+result.clause_count+" заалт. Эх бичвэр баталгаажаагүй хэвээр.";
      status("Хамтын гэрээний ноорог өгөгдөл системд бүртгэгдлээ. Эх бичвэрийн төлөв: нягтлах шаардлагатай.");
    }catch(err){$(".agreement-import-result").textContent="Импорт амжилтгүй: "+err.message;status("Ноорог импортолж чадсангүй: "+err.message,true);}
    finally{button.disabled=false;}
  });
  $(".agreement-connect").addEventListener("click",async()=>{
    const supplied=$(".agreement-token").value.trim(); if(!supplied){status("Токен оруулна уу.",true);return;}
    token=supplied; window.OT_UNION_CONFIG={...(window.OT_UNION_CONFIG||{}),apiBase:api()};
    try{await loadAgreements();$(".agreement-import-draft").hidden=false;status("API холболт амжилттай · гэрээний өгөгдөл уншлаа.");}
    catch(e){token="";status("Холболт амжилтгүй: "+e.message,true);}
  });
  $(".agreement-version-form").addEventListener("submit",async e=>{
    e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));
    try{const row=await req("/collective-agreements",{method:"POST",body:JSON.stringify({...d,signed_at:d.signed_at||null,source_document_id:null})});selected=row.id;await loadAgreements();status("Гэрээний хувилбар бүртгэгдлээ.");}
    catch(err){status("Хадгалж чадсангүй: "+err.message,true);}
  });
  $(".agreement-chapter-form").addEventListener("submit",async e=>{
    e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));d.chapter_number=Number(d.chapter_number);
    try{await req("/collective-agreements/"+selected+"/chapters",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();await selectAgreement(selected);status("Бүлэг хадгалагдлаа.");}
    catch(err){status("Бүлэг хадгалж чадсангүй: "+err.message,true);}
  });
  $(".agreement-clause-form").addEventListener("submit",async e=>{
    e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));d.source_page_start=d.source_page_start?Number(d.source_page_start):null;d.source_page_end=d.source_page_end?Number(d.source_page_end):null;
    try{await req("/collective-agreements/"+selected+"/clauses",{method:"POST",body:JSON.stringify(d)});e.currentTarget.reset();await selectAgreement(selected);status("Заалт бүртгэгдлээ. Эх сурвалжийн төлөв: нягтлах шаардлагатай.");}
    catch(err){status("Заалт хадгалж чадсангүй: "+err.message,true);}
  });
}

function openView(key) {
  const info = pageInfo[key] || pageInfo.overview;
  navButtons.forEach(button => button.classList.toggle("active", button.dataset.view === key));
  document.getElementById("crumbTitle").textContent = info[0];
  const pageTitle = document.getElementById("pageTitle");
  const pageDescription = document.getElementById("pageDescription");
  if (pageTitle) pageTitle.textContent = info[0];
  if (pageDescription) pageDescription.textContent = info[1];

  if (key === "compliance") key = "agreements";

  if (key === "overview") {
    content.innerHTML = initialContent;
    bindNavigation();
    animateWorkspace();
    return;
  }

  const section = document.createElement("section");
  section.className = "module-placeholder";
  const heading = document.createElement("h2");
  heading.textContent = info[0];
  const description = document.createElement("p");
  description.textContent = info[1];

  if (key === "meetings") {
    const frame = document.createElement("iframe");
    frame.className = "meetings-workspace-frame";
    frame.title = "Хурал, ирц, шийдвэрийн удирдлага";
    frame.src = "./meetings.html?embed=1";
    frame.loading = "lazy";
    frame.style.cssText = "display:block;width:100%;min-height:1100px;border:0;background:#fff;border-radius:12px";
    section.append(heading, description, frame);
    content.innerHTML = "";
    content.append(section);
    animateWorkspace();
    setMobileMenu(false);
    section.scrollIntoView({behavior:"auto",block:"start"});
    return;
  }

  if (key === "documents") {
    const frame = document.createElement("iframe");
    frame.className = "documents-workspace-frame";
    frame.title = "Албан бичиг, архивын удирдлага";
    frame.src = "./document-register.html?embed=1";
    frame.loading = "lazy";
    frame.style.cssText = "display:block;width:100%;min-height:1250px;border:0;background:#fff;border-radius:12px";
    section.append(heading, description, frame);
    content.innerHTML = "";
    content.append(section);
    animateWorkspace();
    setMobileMenu(false);
    section.scrollIntoView({behavior:"auto",block:"start"});
    return;
  }

  if (key === "agreements") {
    content.innerHTML = "";
    renderCollectiveAgreementWorkspace(section);
    content.append(section);
    animateWorkspace();
    setMobileMenu(false);
    section.scrollIntoView({behavior:"auto",block:"start"});
    return;
  }

  // Replace the dashboard view with the selected module.
  // Previously the module was appended below the dashboard, making it appear
  // as if navigation did nothing on a phone.
  content.innerHTML = "";
  if (key === "members") { const memberSection=document.createElement("section"); memberSection.className="module-placeholder"; const memberTitle=document.createElement('h2'); memberTitle.textContent='Гишүүдийн мэдээлэл'; const memberIntro=document.createElement('p'); memberIntro.textContent='OT Union Hub-аас зөвшөөрөгдсөн хүрээнд гишүүний лавлах мэдээллийг хайх, харах, нэгтгэх орчин.'; memberSection.append(memberTitle,memberIntro); renderMembersWorkspace(memberSection); content.append(memberSection); animateWorkspace(); setMobileMenu(false); memberSection.scrollIntoView({behavior:"auto",block:"start"}); return; }
  const state = document.createElement("span");
  state.className = "module-state";
  state.textContent = "Дараагийн хөгжүүлэлтийн шатанд API-тай холбогдоно";
  section.append(heading, description, state);

  if (window.OTUnionInnovation && window.OTUnionInnovation.render(section, key)) {
    content.append(section);
    animateWorkspace();
    setMobileMenu(false);
    section.scrollIntoView({ behavior: "auto", block: "start" });
    return;
  }

  if (key === "legal") {
    renderLegalWorkspace(section);
  }

  if (key === "information-requests") {
    renderInformationRequestWorkspace(section);
  }

  if (key === "sector-strategy") {
    renderSectorStrategyWorkspace(section);
  }

  if (key === "ai-center") {
    renderAiCenter(section);
  }

  if (key === "integration") {
    const details = document.createElement("div");
    details.className = "integration-details";
    const statusCard = document.createElement("div");
    statusCard.className = "notice";
    const statusText = document.createElement("div");
    const statusTitle = document.createElement("strong");
    statusTitle.textContent = "Холболтын бэлтгэл хийгдсэн · Бодит синхрончлол идэвхгүй";
    const statusDescription = document.createElement("p");
    statusDescription.textContent = "Alpha Fox-оос API-ийн албан ёсны баримт болон зөвхөн унших эрхтэй серверийн токен ирсний дараа бодит холболтыг туршина.";
    statusText.append(statusTitle, statusDescription);
    statusCard.append(statusText);
    details.append(statusCard);

    const endpointCard = document.createElement("div");
    endpointCard.className = "panel";
    const endpointHeading = document.createElement("h2");
    endpointHeading.textContent = "Дотоод бэлэн байдлын API";
    const endpoint = document.createElement("code");
    endpoint.textContent = "GET /api/v1/integrations/ot-union-hub/status";
    const endpointNote = document.createElement("p");
    endpointNote.textContent = "integrations:read эрх шаарддаг. Зөвхөн холболтын тохиргооны төлөв буцаана; API токен болон гадаад URL харуулахгүй.";
    endpointCard.append(endpointHeading, endpoint, endpointNote);
    details.append(endpointCard);

    const rulesCard = document.createElement("div");
    rulesCard.className = "panel";
    const rulesHeading = document.createElement("h2");
    rulesHeading.textContent = "Мэдээллийн урсгалын зарчим";
    const rules = document.createElement("ul");
    [
      "OT Union Hub нь гишүүнчлэлийн үндсэн бүртгэлийн эх сурвалж.",
      "OT UNION удирдлагын систем гишүүний мэдээллийг зөвхөн эрхийн дагуу уншина.",
      "Гишүүн шинээр бүртгэх, мэдээлэл засах, төлөв болон тойрог өөрчлөх үйлдэл энд байхгүй.",
      "Нууц токен зөвхөн backend орчинд хадгалагдана."
    ].forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      rules.append(li);
    });
    rulesCard.append(rulesHeading, rules);
    details.append(rulesCard);
    section.append(details);
  }

  content.append(section);
  animateWorkspace();
  setMobileMenu(false);
  section.scrollIntoView({ behavior: "smooth", block: "start" });
}

function bindNavigation() {
  document.querySelectorAll("[data-view]").forEach(button => {
    button.addEventListener("click", () => openView(button.dataset.view));
  });
}
bindNavigation();

const sidebar = document.getElementById("sidebar");
const menuToggle = document.getElementById("managementMenuToggle");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");

function setMobileMenu(open) {
  sidebar.classList.toggle("open", open);
  sidebarBackdrop.classList.toggle("visible", open);
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Цэс хаах" : "Цэс нээх");
  document.body.classList.toggle("menu-open", open);
}

menuToggle.setAttribute("aria-controls", "sidebar");
menuToggle.setAttribute("aria-expanded", "false");
menuToggle.addEventListener("click", () => {
  setMobileMenu(!sidebar.classList.contains("open"));
});
sidebarBackdrop.addEventListener("click", () => setMobileMenu(false));
document.addEventListener("keydown", event => {
  if (event.key === "Escape") setMobileMenu(false);
});
document.querySelectorAll("#sidebar [data-view]").forEach(button => {
  button.addEventListener("click", () => setMobileMenu(false));
});

const legalForms = [
  {code:"LEG-MEM-001",name:"Гишүүний хууль зүйн туслалцаа хүсэх маягт",group:"Гишүүний хүсэлт",fields:[["Гишүүний ID","memberId","text"],["Холбоо барих утас","phone","tel"],["Асуудлын төрөл","issueType","select","Ажлаас чөлөөлөлт|Цалин хөлс|Үйлдвэрлэлийн осол|Хөдөлмөрийн нөхцөл|Дарамт, ялгаварлан гадуурхалт|Хамтын гэрээ|Бусад"],["Үйл явдал болсон огноо","eventDate","date"],["Асуудлын тайлбар","description","textarea"],["Хүсэж буй туслалцаа","requestedHelp","textarea"]]},
  {code:"LEG-MEM-002",name:"Төлөөлүүлэх зөвшөөрөл",group:"Гишүүний хүсэлт",fields:[["Гишүүний ID","memberId","text"],["Төлөөлөгчийн нэр","representative","text"],["Холбогдох хэрэг","caseId","text"],["Төлөөллийн хүрээ","scope","textarea"],["Хүчинтэй хугацаа хүртэл","validUntil","date"],["Зөвшөөрлийн тэмдэглэл","consentNote","textarea"]]},
  {code:"LEG-MEM-003",name:"Итгэмжлэлийн бүртгэл",group:"Гишүүний хүсэлт",fields:[["Итгэмжлэлийн дугаар","powerNo","text"],["Итгэмжлэл олгогч","grantor","text"],["Итгэмжлэгдсэн төлөөлөгч","attorney","text"],["Олгосон огноо","issuedDate","date"],["Дуусах огноо","expiryDate","date"],["Эрхийн хүрээ","scope","textarea"]]},
  {code:"LEG-CASE-001",name:"Хэрэг нээх хуудас",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Гишүүний ID","memberId","text"],["Ажил олгогч / тал","otherParty","text"],["Маргааны төрөл","caseType","select","158.1 — шууд шүүх|158.2 — урьдчилан шийдвэрлэх боломжгүй|154 — урьдчилан шийдвэрлэх|Бусад"],["Үйл явдлын огноо","eventDate","date"],["Товч агуулга","summary","textarea"]]},
  {code:"LEG-CASE-002",name:"Хэргийн анхан шатны үнэлгээ",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хэрэглэх хуулийн заалт","legalBasis","text"],["Харьяалал, процессын зам","jurisdiction","textarea"],["Эрсдэлийн үнэлгээ","risk","select","Бага|Дунд|Өндөр|Яаралтай"],["Дутуу баримт","missingEvidence","textarea"],["Хуульчийн анхан дүгнэлт","legalOpinion","textarea"]]},
  {code:"LEG-CASE-003",name:"Нотлох баримтын жагсаалт",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Баримтын нэр","evidenceName","text"],["Баримтын төрөл","evidenceType","text"],["Огноо","evidenceDate","date"],["Эх сурвалж","source","text"],["Нотлох үйл баримт","proves","textarea"],["Файлын холбоос / архивын дугаар","fileRef","text"]]},
  {code:"LEG-CASE-004",name:"Хугацааны хяналтын хуудас",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хуулийн зүйл, заалт","legalBasis","text"],["Хугацаа эхлэх үйл явдал","triggerEvent","text"],["Эхлэх огноо","startDate","date"],["Хугацааны хоног","durationDays","number"],["Хугацаа дуусах өдөр","dueDate","date"],["Хариуцсан ажилтан","owner","text"],["Хуульчийн баталгаажуулалт","lawyerApproval","select","Урьдчилсан тооцоо|Хянаж байна|Баталгаажсан|Тодруулга шаардлагатай"],["Хуульчийн тайлбар","lawyerNote","textarea"]]},
  {code:"LEG-CASE-005",name:"Хэрэг хариуцагч томилох шийдвэр",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Шийдвэрийн дугаар","decisionNo","text"],["Томилогдсон ажилтан","assignee","text"],["Хяналтын хуульч","lawyer","text"],["Томилсон огноо","appointedDate","date"],["Үүрэг, эрх хэмжээ","mandate","textarea"]]},
  {code:"LEG-CASE-006",name:"Хэргийн явцын тайлан",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Тайлант огноо","reportDate","date"],["Хийгдсэн ажиллагаа","actions","textarea"],["Ирсэн хариу, шийдвэр","response","textarea"],["Дараагийн алхам","nextStep","textarea"],["Дараагийн хугацаа","nextDueDate","date"]]},
  {code:"LEG-CASE-007",name:"Хэрэг хаах, хүлээлцэх акт",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хаах үндэслэл","closureReason","textarea"],["Үр дүн","outcome","textarea"],["Гишүүнд мэдэгдсэн огноо","notifiedDate","date"],["Үлдсэн үүрэг","openObligations","textarea"],["Архивын дугаар","archiveRef","text"]]},
  {code:"LEG-REP-001",name:"Улирлын хууль зүйн тайлан",group:"Тайлан, аудит",fields:[["Тайлант улирал","period","text"],["Ирсэн хүсэлтийн тоо","requests","number"],["Нээсэн хэргийн тоо","openedCases","number"],["Хаасан хэргийн тоо","closedCases","number"],["Хугацаа хэтэрсэн тохиолдол","overdueCases","number"],["Гол эрсдэл, санал","risks","textarea"]]},
  {code:"LEG-AUD-001",name:"Хууль зүйн үйл ажиллагааны дотоод аудит",group:"Тайлан, аудит",fields:[["Аудитын дугаар","auditNo","text"],["Хамрах хугацаа","period","text"],["Шалгасан хэрэг / маягтын ID","sampleIds","textarea"],["Илэрсэн зөрчил","findings","textarea"],["Эрсдэлийн түвшин","risk","select","Бага|Дунд|Өндөр|Ноцтой"],["Залруулах арга хэмжээ","correctiveAction","textarea"],["Хариуцагч, дуусах хугацаа","ownerDue","text"]]}
];

function renderLegalWorkspace(section) {
  const storedKey = "otunion_legal_forms_demo_v1";
  let records = [];
  try { records = JSON.parse(localStorage.getItem(storedKey) || "[]"); } catch (_) { records = []; }
  const title = document.createElement("h2");
  title.textContent = "Хууль зүйн туслалцаа ба хэргийн удирдлага";
  const note = document.createElement("div");
  note.className = "notice";
  note.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Туршилтын веб хувилбар — зөвхөн энэ төхөөрөмжид хадгална</strong><p>Энэ preview нь backend, нэвтрэлт, серверийн хамгаалалттай холбогдоогүй. Бодит гишүүний нэр, утас, хэрэг, эрүүл мэнд, нотлох баримт оруулахгүй. Маягтын туршилтын өгөгдөл Chrome-ийн local storage-д хадгалагдана.</p></div>";
  section.append(title,note);
  const summary=document.createElement("div"); summary.className="legal-summary";
  summary.innerHTML="<div><b>12</b><span>Стандарт маягт</span></div><div><b>"+records.length+"</b><span>Энэ төхөөрөмжийн туршилтын бүртгэл</span></div><div><b>Хуульчийн хяналт</b><span>Хугацаа эцэслэн батлах шаардлагатай</span></div>";
  section.append(summary);
  const layout=document.createElement("div"); layout.className="legal-layout";
  const list=document.createElement("div"); list.className="legal-list";
  const formPanel=document.createElement("div"); formPanel.className="legal-form-panel";
  const form=document.createElement("form"); form.className="legal-form";
  const heading=document.createElement("h3"); heading.textContent="Маягт сонгоно уу";
  const sub=document.createElement("p"); sub.textContent="Зүүн талын жагсаалтаас маягт сонгоод туршилтын бүртгэл үүсгэнэ.";
  form.append(heading,sub);
  function showForm(item) {
    form.innerHTML="";
    const h=document.createElement("h3"); h.textContent=item.code+" · "+item.name; form.append(h);
    const desc=document.createElement("p"); desc.textContent="Талбаруудыг бөглөөд туршилтын бүртгэл хадгална."; form.append(desc);
    item.fields.forEach(([label,name,type,opts])=>{
      const wrap=document.createElement("label"); wrap.className="legal-field"; wrap.textContent=label;
      let input;
      if(type==="textarea"){input=document.createElement("textarea");input.rows=3;}
      else if(type==="select"){input=document.createElement("select"); const blank=document.createElement("option");blank.value="";blank.textContent="Сонгох";input.append(blank);opts.split("|").forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;input.append(o);});}
      else {input=document.createElement("input");input.type=type;}
      input.name=name; input.required=["caseNo","memberId","legalBasis","dueDate"].includes(name); wrap.append(input); form.append(wrap);
    });
    const save=document.createElement("button");save.type="submit";save.className="legal-save";save.textContent="Туршилтын бүртгэл хадгалах";form.append(save);
    form.onsubmit=(ev)=>{ev.preventDefault();const data=Object.fromEntries(new FormData(form).entries());records.push({id:item.code+"-"+Date.now(),code:item.code,name:item.name,createdAt:new Date().toISOString(),data});localStorage.setItem(storedKey,JSON.stringify(records));renderRecords();save.textContent="Хадгаллаа ✓";};
  }
  legalForms.forEach(item=>{
    const btn=document.createElement("button");btn.type="button";btn.className="legal-form-choice";btn.innerHTML="<b>"+item.code+"</b><span>"+item.name+"</span>";
    btn.addEventListener("click",()=>showForm(item));list.append(btn);
  });
  const recordsBox=document.createElement("div");recordsBox.className="legal-records";
  function renderRecords(){recordsBox.innerHTML="<h3>Туршилтын бүртгэлүүд</h3>";if(!records.length){const p=document.createElement("p");p.textContent="Одоогоор туршилтын бүртгэл алга.";recordsBox.append(p);return;}records.slice().reverse().forEach(r=>{const row=document.createElement("div");row.className="legal-record";const b=document.createElement("b");b.textContent=r.code+" · "+r.name;const small=document.createElement("small");small.textContent=new Date(r.createdAt).toLocaleString("mn-MN");row.append(b,small);recordsBox.append(row);});}
  formPanel.append(form,recordsBox);layout.append(list,formPanel);section.append(layout);renderRecords();
}


function renderInformationRequestWorkspace(section) {
  const storageKey = "otunion_information_requests_demo_v1";
  let requests = [];
  try { requests = JSON.parse(localStorage.getItem(storageKey) || "[]"); } catch (_) { requests = []; }
  const title = document.createElement("h2");
  title.textContent = "Хамтын хэлэлцээний мэдээлэл хүсэлт";
  const notice = document.createElement("div");
  notice.className = "notice";
  notice.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Туршилтын горим</strong><p>Энэ preview-д оруулсан мэдээлэл зөвхөн энэ төхөөрөмжийн browser-д хадгалагдана. Бодит компанийн нууц, ажилтны хувийн мэдээлэл, баримт бичиг бүү оруул.</p></div>";
  section.append(title, notice);

  const panel = document.createElement("div");
  panel.className = "legal-form-panel";
  const form = document.createElement("form");
  form.className = "legal-form";
  const heading = document.createElement("h3");
  heading.textContent = "Мэдээлэл хүсэх бүртгэл";
  form.append(heading);

  const fields = [
    ["Шалгах асуудлын зорилго", "purpose", "textarea"],
    ["Хамтын гэрээний бүлэг, зүйл, заалт", "agreementClause", "text"],
    ["Мэдээлэл хамрах эхлэх огноо", "periodStart", "date"],
    ["Мэдээлэл хамрах дуусах огноо", "periodEnd", "date"],
    ["Хүсэж буй мэдээлэл (нэг мөрөнд нэг зүйл)", "requestedItems", "textarea"],
    ["Нууцлалын ангилал", "confidentiality", "select"]
  ];
  fields.forEach(([label, name, type]) => {
    const wrap = document.createElement("label");
    wrap.className = "legal-field";
    wrap.textContent = label;
    let input;
    if (type === "textarea") { input = document.createElement("textarea"); input.rows = 3; }
    else if (type === "select") {
      input = document.createElement("select");
      [["aggregated_anonymized","Нэгтгэсэн, нэргүйжүүлсэн"],["open","Нээлттэй"],["restricted","Хязгаарлагдмал"],["confidential","Нууц — эрх зүйн үндэслэл шаардлагатай"]].forEach(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;input.append(o);});
    } else { input = document.createElement("input"); input.type = type; }
    input.name = name;
    input.required = true;
    wrap.append(input);
    form.append(wrap);
  });
  const lawful = document.createElement("p");
  lawful.className = "field-hint";
  lawful.textContent = "Зорилго: зөвхөн хамтын хэлэлцээ болон хамтын гэрээний хэрэгжилтийн хяналт. Хүсэлтийн хугацааг холбогдох хууль, гэрээ, тохиролцоонд тулган тогтооно.";
  form.append(lawful);
  const save = document.createElement("button");
  save.type = "submit";
  save.className = "legal-save";
  save.textContent = "Туршилтын хүсэлт бүртгэх";
  form.append(save);
  form.addEventListener("submit", event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    if (data.periodStart > data.periodEnd) { alert("Эхлэх огноо дуусах огнооноос хойш байж болохгүй."); return; }
    const record = {
      id: "INFO-" + Date.now(),
      createdAt: new Date().toISOString(),
      status: "Хариу хүлээж байгаа",
      purpose: data.purpose,
      agreementClause: data.agreementClause,
      periodStart: data.periodStart,
      periodEnd: data.periodEnd,
      requestedItems: data.requestedItems.split("\n").map(x=>x.trim()).filter(Boolean),
      confidentiality: data.confidentiality,
      response: "",
      refusalReason: ""
    };
    requests.push(record);
    localStorage.setItem(storageKey, JSON.stringify(requests));
    renderList();
    form.reset();
  });
  panel.append(form);
  const records = document.createElement("div");
  records.className = "legal-records";
  function renderList() {
    records.innerHTML = "<h3>Хүсэлтийн бүртгэл</h3>";
    if (!requests.length) { const p=document.createElement("p");p.textContent="Одоогоор хүсэлт бүртгээгүй.";records.append(p);return; }
    requests.slice().reverse().forEach(item=>{
      const row=document.createElement("div");row.className="legal-record";
      const name=document.createElement("b");name.textContent=item.id+" · "+item.agreementClause;
      const meta=document.createElement("small");meta.textContent=item.status+" · "+item.periodStart+" — "+item.periodEnd+" · "+new Date(item.createdAt).toLocaleString("mn-MN");
      row.append(name,meta);
      const detail=document.createElement("p");detail.textContent=item.purpose;row.append(detail);
      records.append(row);
    });
  }
  panel.append(records);
  section.append(panel);
  renderList();
}


function renderSectorStrategyWorkspace(section) {
  const key = "otunion_sector_strategy_demo_v1";
  let updates = [];
  try { updates = JSON.parse(localStorage.getItem(key) || "[]"); } catch (_) { updates = []; }
  const notice = document.createElement("div");
  notice.className = "notice";
  notice.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Стратегийн ажлын модуль · Туршилтын горим</strong><p>Энэ модуль нь стратегийн зорилго, чиглэл, хэрэгжилтийн үзүүлэлтийг удирдлагын вебэд харуулна. Одоогоор зөвхөн энэ төхөөрөмжийн browser-д хадгална. Бодит гишүүдийн хувийн мэдээлэл оруулахгүй.</p></div>";
  section.append(notice);

  const intro = document.createElement("div");
  intro.className = "panel";
  const introTitle = document.createElement("h2");
  introTitle.textContent = "342 · Уул уурхайн салбарын 50%-ийн стратеги";
  const introText = document.createElement("p");
  introText.textContent = "Уул уурхайн салбарын нийт ажиллагчдын 50%-д үйлдвэрчний эвлэлийн зохион байгуулалттай хамтын төлөөлөл, эрх хамгааллын боломж хүргэх урт хугацааны зорилго. Энэ нь батлагдсан статистик биш, стратегийн зорилтот түвшин юм.";
  intro.append(introTitle, introText);
  section.append(intro);

  const pillars = [
    ["01","Гишүүнчлэлийн хамрах хүрээ","Суурь судалгаа, сайн дурын элсэлт, гишүүнчлэлийн баталгаажуулалт."],
    ["02","Гэрээт ажилтны эрх ашиг","Хөдөлмөрийн нөхцөл, цалин, ээлж, ХАБЭА, нийгмийн хамгааллын судалгаа ба дэмжлэг."],
    ["03","Салбарын хамтын ажиллагаа","Уул уурхайн үйлдвэрчний эвлэлүүдийн мэдээлэл солилцоо, хамтарсан санаачилга."],
    ["04","Хамтын хэлэлцээ","Төлөөлөх эрх, хэлэлцээний талуудын эрх зүйн үндэслэлд тулгуурласан салбарын бодлогын санал."],
    ["05","Цахим мэдээллийн дэд бүтэц","OT UNION HUB, evlel.mn болон удирдлагын системийн зөвшөөрөлтэй уялдаа."]
  ];
  const grid = document.createElement("div");
  grid.className = "metric-grid";
  pillars.forEach(([num,title,desc]) => {
    const card=document.createElement("div"); card.className="metric-card";
    const top=document.createElement("span");top.className="metric-top";
    const n=document.createElement("span");n.textContent=num;
    const badge=document.createElement("span");badge.className="metric-icon gold";badge.textContent="◎";
    top.append(n,badge);
    const h=document.createElement("strong");h.textContent=title;
    const p=document.createElement("small");p.textContent=desc;
    card.append(top,h,p);grid.append(card);
  });
  section.append(grid);

  const timeline=document.createElement("div");timeline.className="panel";
  const th=document.createElement("h2");th.textContent="2027–2030 оны хэрэгжилтийн үе шат";
  timeline.append(th);
  [["2027","Суурь судалгаа","Салбарын ажиллагчдын тоо, одоогийн эвлэлүүд, гишүүнчлэлийн баталгаатай суурь үзүүлэлт тогтоох."],["2028","Зохион байгуулалт","Гэрээт байгууллагын ажилтнуудтай сайн дурын уулзалт, мэдээлэл, хууль зүйн дэмжлэг."],["2029","Салбарын хамтын ажиллагаа","Үйлдвэрчний эвлэлүүдийн зөвлөлдөх сүлжээ, хамтарсан судалгаа, бодлогын санал."],["2030","50%-ийн зорилтот түвшин","Суурь судалгаагаар баталгаажсан нийт ажиллагчдын 50%-д хүрэх ахицыг үнэлэх."]].forEach(([year,title,desc])=>{
    const row=document.createElement("div");row.className="principle";
    const y=document.createElement("span");y.textContent=year;
    const body=document.createElement("div");const b=document.createElement("b");b.textContent=title;const p=document.createElement("small");p.textContent=desc;body.append(b,p);row.append(y,body);timeline.append(row);
  });
  section.append(timeline);

  const kpi=document.createElement("div");kpi.className="panel";
  const kh=document.createElement("h2");kh.textContent="Стратегийн KPI хяналт";
  const kp=document.createElement("p");kp.textContent="Бодит тоон суурь мэдээлэл баталгаажаагүй тул одоогоор зорилтот хувийг бодит гүйцэтгэл гэж харуулахгүй.";
  const list=document.createElement("ul");
  ["Салбарын нийт ажиллагчдын баталгаажсан тоо","Идэвхтэй, давхардаагүй ҮЭ-ийн гишүүдийн тоо","Гишүүнчлэлийн хамрах хувь","Шинээр зохион байгуулагдсан, хууль ёсоор бүртгэгдсэн эвлэл","Гэрээт ажилтнуудад үзүүлсэн эрх хамгааллын үйлчилгээ","Хамтын ажиллагааны санамж бичиг, хамтарсан судалгааны тоо"].forEach(t=>{const li=document.createElement("li");li.textContent=t;list.append(li);});
  kpi.append(kh,kp,list);section.append(kpi);

  const formPanel=document.createElement("div");formPanel.className="legal-form-panel";
  const form=document.createElement("form");form.className="legal-form";
  const fh=document.createElement("h3");fh.textContent="Хэрэгжилтийн ажлын тэмдэглэл";
  form.append(fh);
  [["Ажлын чиглэл","category","select"],["Хийгдсэн ажил / үр дүн","description","textarea"],["Хариуцсан нэгж / ажилтан","owner","text"],["Дараагийн алхам","nextStep","textarea"],["Хугацаа","dueDate","date"]].forEach(([label,name,type])=>{
    const wrap=document.createElement("label");wrap.className="legal-field";wrap.textContent=label;let input;
    if(type==="textarea"){input=document.createElement("textarea");input.rows=3;}
    else if(type==="select"){input=document.createElement("select");["Суурь судалгаа","Гишүүнчлэл","Гэрээт ажилтны эрх ашиг","Салбарын хамтын ажиллагаа","Хамтын хэлэлцээ","Цахим систем","KPI хяналт"].forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;input.append(o);});}
    else{input=document.createElement("input");input.type=type;}
    input.name=name;input.required=true;wrap.append(input);form.append(wrap);
  });
  const save=document.createElement("button");save.type="submit";save.className="legal-save";save.textContent="Тэмдэглэл хадгалах";form.append(save);
  form.addEventListener("submit",ev=>{ev.preventDefault();const data=Object.fromEntries(new FormData(form).entries());updates.push({id:"STR-"+Date.now(),createdAt:new Date().toISOString(),...data});localStorage.setItem(key,JSON.stringify(updates));form.reset();renderUpdates();});
  const records=document.createElement("div");records.className="legal-records";
  function renderUpdates(){records.innerHTML="<h3>Хэрэгжилтийн тэмдэглэл</h3>";if(!updates.length){const p=document.createElement("p");p.textContent="Одоогоор тэмдэглэл алга.";records.append(p);return;}updates.slice().reverse().forEach(item=>{const row=document.createElement("div");row.className="legal-record";const b=document.createElement("b");b.textContent=item.category+" · "+item.owner;const p=document.createElement("p");p.textContent=item.description;const small=document.createElement("small");small.textContent="Хугацаа: "+item.dueDate+" · "+new Date(item.createdAt).toLocaleString("mn-MN");row.append(b,p,small);records.append(row);});}
  formPanel.append(form,records);section.append(formPanel);renderUpdates();
}



function renderAiCenter(section) {
  const tools = [
    ["legal-research","Хууль зүйн судлаач","Хуулийн заалт, хүчин төгөлдөр эх сурвалж, хэрэглэх нөхцөлийг ялгаж тайлбарла."],
    ["case-review","Маргаан, хэргийн шинжээч","Үйл баримт, нотлох баримт, хугацаа, процессын эрсдэлийг бүтэцтэй шинжил."],
    ["agreement-review","Хамтын гэрээний шинжээч","Гэрээний заалт, хэрэгжилт, зөрүү, шаардлагатай нотлох баримтыг харьцуул."],
    ["document-drafter","Албан бичиг боловсруулагч","Албан бичгийн зорилго, үндэслэл, шаардлага, хугацаа, хавсралтыг боловсруул."],
    ["meeting-assistant","Хурал, хэлэлцээний туслах","Хэлэлцэх асуудал, тэмдэглэл, шийдвэр, үүрэг даалгаврыг цэгцэл."],
    ["policy-builder","Бодлого, дүрмийн туслах","Бодлого, дүрэм, стратеги, хэрэгжүүлэх төлөвлөгөөний төсөл гарга."],
    ["analytics","Ухаалаг дата шинжилгээ","Өгөгдлийн чиг хандлага, KPI, эрсдэл, дүгнэлтийг тайлбарла."],
    ["voice-of-members","Гишүүдийн саналын шинжилгээ","Санал хүсэлтийг сэдэв, давтамж, нөлөөлөл, шийдвэрлэх арга хэмжээгээр ангил."],
    ["safety-insights","ХАБЭА эрсдэлийн шинжилгээ","Аюул, осол, зөрчлийн давтагдах шалтгаан ба урьдчилан сэргийлэх арга хэмжээг тодорхойл."],
    ["knowledge-base","ҮЭХ мэдлэгийн сан","Өгсөн баталгаатай баримтаас асуултад хариулж, эх сурвалжийн заалтыг дурд."],
    ["translation","Орчуулга, найруулга","Утгыг алдагдуулахгүйгээр албан, мэргэжлийн найруулгаар орчуулж зас."],
    ["workflow-ai","Ухаалаг ажлын урсгал","Ажлыг үе шат, хариуцагч, хугацаа, хамаарал, үр дүнгээр төлөвлө."]
  ];
  const note=document.createElement("div");note.className="notice";
  const n=document.createElement("span");n.className="notice-symbol";n.textContent="✧";
  const body=document.createElement("div");const strong=document.createElement("strong");strong.textContent="OT UNION · AI ажлын төв";
  const p=document.createElement("p");p.textContent="Бодит AI хариулт авахын тулд хамгаалалттай backend, AI_API_KEY болон нэвтрэлтийн үйлчилгээ идэвхтэй байх шаардлагатай. API түлхүүрийг энэ хуудсанд бүү оруул.";
  body.append(strong,p);note.append(n,body);section.append(note);
  const panel=document.createElement("section");panel.className="panel";
  const h=document.createElement("h2");h.textContent="Ухаалаг туслахаа сонгох";
  const select=document.createElement("select");select.className="legal-field";
  tools.forEach(([id,title])=>{const o=document.createElement("option");o.value=id;o.textContent=title;select.append(o);});
  const taskLabel=document.createElement("label");taskLabel.className="legal-field";taskLabel.textContent="Даалгавар / асуулт";
  const task=document.createElement("textarea");task.rows=6;task.placeholder="Жишээ: Хамтын гэрээний хэрэгжилтийг үнэлэх шалгуур гарга...";
  taskLabel.append(task);
  const contextLabel=document.createElement("label");contextLabel.className="legal-field";contextLabel.textContent="Нэмэлт нөхцөл, баримтын товч агуулга (заавал биш)";
  const context=document.createElement("textarea");context.rows=4;context.placeholder="Нууц болон хувийн мэдээлэл оруулахгүй.";
  contextLabel.append(context);
  const actions=document.createElement("div");actions.className="form-actions";
  const send=document.createElement("button");send.type="button";send.className="legal-save";send.textContent="AI-д илгээх";
  const copy=document.createElement("button");copy.type="button";copy.className="secondary-button";copy.textContent="Хариуг хуулах";
  actions.append(send,copy);
  const output=document.createElement("textarea");output.rows=12;output.readOnly=true;output.placeholder="AI-ийн бодит хариу энд гарна.";
  const tokenLabel=document.createElement("label");tokenLabel.className="legal-field";tokenLabel.textContent="Нэвтрэх эрхийн access token";
  const tokenInput=document.createElement("input");tokenInput.type="password";tokenInput.autocomplete="off";tokenInput.placeholder="Баталгаажсан access token";tokenLabel.append(tokenInput);
  const status=document.createElement("p");status.className="module-state";status.textContent="AI API нь хамгаалалттай нэвтрэх токен шаарддаг. Токен энэ хуудсанд хадгалагдахгүй.";
  send.addEventListener("click",async()=>{
    if(!task.value.trim()){status.textContent="Эхлээд даалгавраа бичнэ үү.";return;}
    const token=tokenInput.value.trim();if(!token){status.textContent="AI ашиглахын тулд эрх бүхий access token оруулна уу.";return;}
    const apiBase=(window.OT_UNION_CONFIG?.apiBase||"").trim().replace(/\/$/,"");if(!apiBase||!apiBase.startsWith("/")||apiBase.startsWith("//")){status.textContent="Хамгаалагдсан same-origin API/BFF хараахан тохируулагдаагүй байна.";return;}
    send.disabled=true;send.textContent="AI боловсруулж байна...";status.textContent="Сервертэй холбогдож байна...";
    try{
      const response=await fetch(apiBase+"/ai/chat",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+token},body:JSON.stringify({assistant:select.value,task:task.value.trim(),context:context.value.trim()})});
      const data=await response.json().catch(()=>({}));
      if(!response.ok){const detail=data.detail||("HTTP "+response.status);throw new Error(detail);}
      output.value=data.answer||"AI хариу буцаасангүй.";
      status.textContent="Амжилттай · "+(data.model||"AI загвар");
    }catch(error){
      status.textContent="Холболт амжилтгүй: "+(error.message||"серверт хүрсэнгүй")+". Backend, HTTPS, CORS болон нэвтрэлтийн тохиргоог шалгана уу.";
    }finally{send.disabled=false;send.textContent="AI-д илгээх";}
  });
  copy.addEventListener("click",async()=>{if(!output.value){status.textContent="Хуулах AI хариу алга байна.";return;}try{await navigator.clipboard.writeText(output.value);status.textContent="AI хариуг хууллаа.";}catch(_){output.focus();output.select();status.textContent="Текстийг сонголоо. Copy командыг ашиглана уу."; }});
  panel.append(h,select,taskLabel,contextLabel,tokenLabel,actions,output,status);section.append(panel);
}
