/* OT UNION — API-connected innovation workspaces.
 * API token remains in memory only; local preview is clearly labelled. */
(() => {
  const modules = {
    command:{title:"Ухаалаг удирдлагын төв",desc:"Хорооны ажлын явц, хугацаа, хариуцагч, эрсдэлийн нэгдсэн хяналт.",fields:["Ажлын нэр","Хариуцагч","Дуусах огноо","Төлөв"]},
    compliance:{title:"Хамтын гэрээний хэрэгжилтийн хяналт",desc:"2025–2027 оны хамтын гэрээний 84 заалтын биелэлт, нотлох баримт, хугацааны хяналт.",fields:["Заалтын дугаар","Хариуцсан тал","Хугацаа","Биелэлтийн төлөв"]},
    disputes:{title:"Хууль зүйн хэрэг, маргааны удирдлага",desc:"Хэрэг тус бүрийн материал, шүүхийн тов, хүсэлт, тайлбар, шийдвэрлэлтийн мөр.",fields:["Хэргийн нэр / дугаар","Маргааны төрөл","Дараагийн хугацаа","Төлөв"]},
    safetyhub:{title:"Уурхайчны аюулгүй байдлын мэдээллийн төв",desc:"Аюултай нөхцөл, осол, зөрчлийг мэдээлж, арга хэмжээний явцыг хянах.",fields:["Мэдээллийн төрөл","Байршил / хэсэг","Огноо","Тайлбар"]},
    tasks:{title:"Ухаалаг даалгавар, шийдвэрийн систем",desc:"Хурлын шийдвэрээс даалгавар үүсгэж, хариуцагч, хугацаа, нотолгоог хянана.",fields:["Шийдвэр / даалгавар","Хариуцагч","Хугацаа","Гүйцэтгэлийн төлөв"]},
    insights:{title:"Гишүүдийн саналын ухаалаг шинжилгээ",desc:"Санал хүсэлтийг сэдвээр ангилж, давтамж ба тулгамдсан асуудлыг нэгтгэнэ.",fields:["Саналын сэдэв","Асуудлын тайлбар","Нууцлал","Огноо"]},
    signatures:{title:"Цахим баримт бичиг, гарын үсгийн төв",desc:"Албан бичиг, шийдвэр, хурлын тэмдэглэлийн хувилбар ба баталгаажуулалтын хяналт.",fields:["Баримт бичгийн нэр","Баримтын төрөл","Хянагч","Гарын үсгийн төлөв"]},
    transparency:{title:"Санхүүгийн ил тод байдлын систем",desc:"Төсөв, орлого, зарлага, гүйлгээний баримт, зөвшөөрөл ба аудитын мөр.",fields:["Гүйлгээний утга","Орлого / зарлага","Дүн (₮)","Баталгаажуулалтын төлөв"]},
    newsroom:{title:"Эвлэл.мн редакцын удирдлага",desc:"Редакцын төлөвлөгөө, нийтлэлийн хяналт, медиа сан, нийтлэх календарь.",fields:["Нийтлэлийн гарчиг","Контентын төрөл","Хариуцсан редактор","Нийтлэх огноо"]},
    performance:{title:"Ажилтны гүйцэтгэлийн үнэлгээ",desc:"Хорооны ажилтан, тойргийн тэргүүлэгчдийн төлөвлөгөө, KPI, хагас жилийн үнэлгээ.",fields:["Ажил / зорилт","Албан үүрэг","Үнэлгээний хугацаа","Гүйцэтгэлийн төлөв"]},
    knowledge:{title:"OT UNION AI мэдлэгийн сан",desc:"Зөвшөөрөгдсөн дүрэм, гэрээ, хууль, хурлын шийдвэрээс эх сурвалжтай хайлт.",fields:["Хайх асуулт","Баримтын төрөл","Хамаарах огноо"]},
    circlepulse:{title:"Тойргийн амьд ажиллагааны самбар",desc:"Одоогийн 9 тойргийн идэвх, санал, хурал, асуудлын тайлан; 15 тойрогт тэлэх бүтэц.",fields:["Тойрог","Уулзалтын огноо","Төлөөлөгч","Төлөв"]}
  };
  let accessToken = "";
  const esc = s => String(s ?? "").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  const apiBase = () => (window.OT_UNION_CONFIG?.apiBase || "/api/v1").replace(/\/$/,"");
  const localKey = key => "otunion-preview-"+key;
  const localRows = key => JSON.parse(localStorage.getItem(localKey(key)) || "[]");
  async function request(path, options={}) {
    const headers={"Content-Type":"application/json",...(options.headers||{})};
    if(accessToken) headers.Authorization="Bearer "+accessToken;
    const response=await fetch(apiBase()+path,{...options,headers});
    if(!response.ok){let message="API алдаа ("+response.status+")";try{const body=await response.json();message=body.detail||message;}catch{}throw new Error(message);}
    if(response.status===204)return null;
    return response.json();
  }
  function render(section,key){
    const m=modules[key]; if(!m)return false;
    const wrap=document.createElement("div");wrap.className="innovation-workspace";
    wrap.innerHTML='<div class="innovation-banner"><b>ХАМГААЛАЛТТАЙ API ХОЛБОЛТ</b><span>API холбогдоогүй үед зөвхөн туршилтын browser хадгалалт ашиглана. Нууц болон хувийн мэдээллийг API-ийн хамгаалалт баталгаажаагүй бол бүү оруул.</span></div>'+
      '<section class="innovation-panel innovation-connection"><h3>Серверийн холболт</h3><label>API үндсэн хаяг<input class="innovation-api" value="'+esc(apiBase())+'" autocomplete="url"></label><label>Нэвтрэх токен <input class="innovation-token" type="password" autocomplete="off" placeholder="Зөвшөөрөгдсөн access token"></label><div class="innovation-connection-actions"><button type="button" class="innovation-connect">Холболтыг шалгах</button><span class="innovation-connection-state">Токен оруулаагүй · зөвхөн локал туршилт</span></div><small>Токен энэ хуудасны санах ойд л хадгалагдана. Хаахад арилна. Чат руу токен бүү илгээгээрэй.</small></section>'+
      '<div class="innovation-stats"><div><strong class="innovation-count">0</strong><small>Бүртгэл</small></div><div><strong class="innovation-mode">Local</strong><small>Өгөгдлийн эх үүсвэр</small></div><div><strong>12</strong><small>Шинэ боломж</small></div></div>'+(key==="command"?'<section class="innovation-panel innovation-alerts"><h3>Хугацааны хяналт</h3><div class="innovation-alert-content">API холболт хийсний дараа хугацаа хэтэрсэн болон ойртсон ажлыг харуулна.</div></section>':'')+
      '<div class="innovation-grid"><section class="innovation-panel"><h3>Модулийн зориулалт</h3><p>'+esc(m.desc)+'</p><p class="innovation-note">Бүртгэлийн талбаруудыг энэ модульд тохируулсан.</p></section><section class="innovation-panel"><h3>Шинэ бүртгэл</h3><form class="innovation-form">'+m.fields.map((field,i)=>'<label>'+esc(field)+(i===m.fields.length-1&&/Төлөв|төлөв/.test(field)?'<select name="f'+i+'"><option value="new">Шинэ</option><option value="review">Хянагдаж байна</option><option value="in_progress">Хэрэгжиж байна</option><option value="done">Биелсэн</option><option value="archived">Архивласан</option></select>':'<input name="f'+i+'" '+(i===0?'required':'')+' type="'+(/огноо|хугацаа/i.test(field)?'date':'text')+'" placeholder="Мэдээлэл оруулах">')+'</label>').join("")+'<label>Нэгдсэн хариуцагч<input name="_owner" type="text" placeholder="Хариуцах ажилтан / нэгж"></label><label>Гүйцэтгэл (%)<input name="_progress" type="number" min="0" max="100" step="1" value="0"></label><button class="innovation-save" type="submit">Бүртгэл хадгалах</button></form></section></div>'+
      '<section class="innovation-panel innovation-records"><div class="innovation-record-head"><h3>Бүртгэлийн жагсаалт</h3><button type="button" class="innovation-refresh">Шинэчлэх</button></div><div class="innovation-record-list"></div></section>';
    section.append(wrap);
    const status=wrap.querySelector(".innovation-connection-state"),list=wrap.querySelector(".innovation-record-list");
    let mode="local",records=[],editingId=null;
    const setMode=(value)=>{mode=value;wrap.querySelector(".innovation-mode").textContent=value==="api"?"API":"Local";};
    function draw(){
      wrap.querySelector(".innovation-count").textContent=records.length;
      list.innerHTML=records.length?records.map((r,i)=>{const vals=r._local?r.values:[r.title,...Object.values(r.payload||{})];const owner=r._local?(r.values[r.values.length-2]||""):(r.payload||{}).__owner||"";const progress=r._local?(r.values[r.values.length-1]||"0"):(r.payload||{}).__progress||"0";return '<article class="innovation-record"><div><b>#'+(i+1)+' · '+esc(vals[0]||r.title||"Бүртгэл")+'</b><button type="button" class="innovation-edit" data-id="'+esc(r.id||i)+'">Засах</button><button type="button" class="innovation-archive" data-id="'+esc(r.id||i)+'">Архивлах</button></div><span>'+esc(vals.slice(1).filter(Boolean).join(" · "))+(owner?" · Хариуцагч: "+esc(owner):"")+" · Гүйцэтгэл: "+esc(progress)+"% · "+esc(r.status||"new")+'</span></article>';}).join(""):'<p class="innovation-empty">Одоогоор бүртгэл алга.</p>';
      list.querySelectorAll(".innovation-edit").forEach(btn=>btn.addEventListener("click",()=>{const rec=records.find(x=>String(x.id)===String(btn.dataset.id));if(!rec)return;editingId=String(rec.id);const vals=rec._local?rec.values:[rec.title,...m.fields.slice(1).map(field=>/огноо|хугацаа/i.test(field)?(rec.due_date||"").slice(0,10):/төлөв/i.test(field)?rec.status:(rec.payload||{})[field]||"")];const form=wrap.querySelector(".innovation-form");m.fields.forEach((field,i)=>{const input=form.elements["f"+i];if(input)input.value=vals[i]||"";});form.elements["_owner"].value=rec._local?(rec.values[rec.values.length-2]||""):(rec.payload||{}).__owner||"";form.elements["_progress"].value=rec._local?(rec.values[rec.values.length-1]||"0"):(rec.payload||{}).__progress||"0";wrap.querySelector(".innovation-save").textContent="Өөрчлөлт хадгалах";form.scrollIntoView({behavior:"smooth",block:"center"});}));
      list.querySelectorAll(".innovation-archive").forEach(btn=>btn.addEventListener("click",async()=>{const rec=records.find(x=>String(x.id)===String(btn.dataset.id));if(!rec)return;try{if(mode==="api"&&!rec._local)await request("/innovation-records/"+rec.id,{method:"DELETE"});else{const rows=localRows(key);const index=Number(btn.dataset.id);if(Number.isInteger(index)&&index>=0)rows.splice(index,1);else return;localStorage.setItem(localKey(key),JSON.stringify(rows));}await load();}catch(e){status.textContent=e.message;} }));
    }
    async function load(){
      try{if(accessToken){const data=await request("/innovation-records?module_key="+encodeURIComponent(key));records=data;setMode("api");status.textContent="Сервертэй холбогдсон · "+data.length+" бүртгэл";if(key==="command")await loadDeadlineAlerts();}else{records=localRows(key).map((values,i)=>({_local:true,id:String(i),values,status:values[values.length-1]||"new"}));setMode("local");status.textContent="Токен оруулаагүй · локал туршилтын өгөгдөл";}draw();}
      catch(e){records=localRows(key).map((values,i)=>({_local:true,id:String(i),values,status:"local"}));setMode("local");status.textContent="API холболт амжилтгүй: "+e.message+" · локал горим";draw();}
    }
    async function loadDeadlineAlerts(){
      const target=wrap.querySelector(".innovation-alert-content");if(!target)return;
      try{
        const [late,soon]=await Promise.all([request("/innovation-records/overdue"),request("/innovation-records/due-soon?days=7")]);
        const rows=[...late.map(x=>({...x,_deadline:"Хугацаа хэтэрсэн"})),...soon.map(x=>({...x,_deadline:"7 хоногт дуусна"}))];
        target.innerHTML=rows.length?rows.map(x=>'<article class="innovation-record"><b>'+esc(x.title)+'</b><span>'+esc(x._deadline)+' · '+esc(x.module_key)+' · '+esc(x.due_date||"")+'</span></article>').join(""):'<p class="innovation-empty">Хугацаа хэтэрсэн болон ойрын 7 хоногт дуусах ажил алга.</p>';
      }catch(e){target.textContent="Хугацааны мэдээлэл авах боломжгүй: "+e.message;}
    }
    wrap.querySelector(".innovation-connect").addEventListener("click",async()=>{const base=wrap.querySelector(".innovation-api").value.trim();if(base)window.OT_UNION_CONFIG={...(window.OT_UNION_CONFIG||{}),apiBase:base};accessToken=wrap.querySelector(".innovation-token").value.trim();if(!accessToken){status.textContent="Токен оруулна уу.";return;}try{await request("/innovation-records?module_key="+encodeURIComponent(key));await load();}catch(e){status.textContent="Холболт амжилтгүй: "+e.message;}});
    wrap.querySelector(".innovation-refresh").addEventListener("click",load);
    wrap.querySelector("form").addEventListener("submit",async e=>{e.preventDefault();const formData=new FormData(e.currentTarget);const values=m.fields.map((_,i)=>String(formData.get("f"+i)||"").trim());const owner=String(formData.get("_owner")||"").trim();const progress=Math.max(0,Math.min(100,Number(formData.get("_progress")||0)));const payload={__owner:owner,__progress:progress};m.fields.slice(1).forEach((field,i)=>{if(!/огноо|хугацаа/i.test(field)&&!/төлөв/i.test(field))payload[field]=values[i+1]||"";});const title=values[0];const dateIndex=m.fields.findIndex(field=>/огноо|хугацаа/i.test(field));const dueDate=dateIndex>=0&&values[dateIndex]?new Date(values[dateIndex]+"T23:59:59+08:00").toISOString():null;const statusIndex=m.fields.findIndex(field=>/төлөв/i.test(field));const statusValue=statusIndex>=0?values[statusIndex]:"new";try{if(accessToken&&mode==="api"){if(editingId){await request("/innovation-records/"+editingId,{method:"PATCH",body:JSON.stringify({title,status:statusValue,due_date:dueDate,payload})});}else{await request("/innovation-records",{method:"POST",body:JSON.stringify({module_key:key,title,status:statusValue,due_date:dueDate,payload})});}}else{const rows=localRows(key);if(editingId!==null){const index=Number(editingId);rows[index]=[...values,owner,String(progress)];}else rows.unshift([...values,owner,String(progress)]);localStorage.setItem(localKey(key),JSON.stringify(rows));}editingId=null;e.currentTarget.reset();wrap.querySelector(".innovation-save").textContent="Бүртгэл хадгалах";await load();}catch(err){status.textContent="Хадгалж чадсангүй: "+err.message;}});
    load();return true;
  }
  window.OTUnionInnovation={render,modules};
})();