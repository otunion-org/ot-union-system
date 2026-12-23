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
      '<div class="innovation-stats"><div><strong class="innovation-count">0</strong><small>Бүртгэл</small></div><div><strong class="innovation-mode">Local</strong><small>Өгөгдлийн эх үүсвэр</small></div><div><strong>12</strong><small>Шинэ боломж</small></div></div>'+
      '<div class="innovation-grid"><section class="innovation-panel"><h3>Модулийн зориулалт</h3><p>'+esc(m.desc)+'</p><p class="innovation-note">Бүртгэлийн талбаруудыг энэ модульд тохируулсан.</p></section><section class="innovation-panel"><h3>Шинэ бүртгэл</h3><form class="innovation-form">'+m.fields.map((field,i)=>'<label>'+esc(field)+(i===m.fields.length-1&&/Төлөв|төлөв/.test(field)?'<select name="f'+i+'"><option value="new">Шинэ</option><option value="review">Хянагдаж байна</option><option value="in_progress">Хэрэгжиж байна</option><option value="done">Биелсэн</option><option value="overdue">Хугацаа хэтэрсэн</option></select>':'<input name="f'+i+'" '+(i===0?'required':'')+' placeholder="Мэдээлэл оруулах">')+'</label>').join("")+'<button class="innovation-save" type="submit">Бүртгэл хадгалах</button></form></section></div>'+
      '<section class="innovation-panel innovation-records"><div class="innovation-record-head"><h3>Бүртгэлийн жагсаалт</h3><button type="button" class="innovation-refresh">Шинэчлэх</button></div><div class="innovation-record-list"></div></section>';
    section.append(wrap);
    const status=wrap.querySelector(".innovation-connection-state"),list=wrap.querySelector(".innovation-record-list");
    let mode="local",records=[];
    const setMode=(value)=>{mode=value;wrap.querySelector(".innovation-mode").textContent=value==="api"?"API":"Local";};
    function draw(){
      wrap.querySelector(".innovation-count").textContent=records.length;
      list.innerHTML=records.length?records.map((r,i)=>{const vals=r._local?r.values:[r.title,...Object.values(r.payload||{})];return '<article class="innovation-record"><div><b>#'+(i+1)+' · '+esc(vals[0]||r.title||"Бүртгэл")+'</b><button type="button" class="innovation-archive" data-id="'+esc(r.id||i)+'" '+(r._local?'':'')+'>Архивлах</button></div><span>'+esc(vals.slice(1).filter(Boolean).join(" · "))+' · '+esc(r.status||"new")+'</span></article>';}).join(""):'<p class="innovation-empty">Одоогоор бүртгэл алга.</p>';
      list.querySelectorAll(".innovation-archive").forEach(btn=>btn.addEventListener("click",async()=>{const rec=records[Number(btn.dataset.id)]||records.find(x=>x.id===btn.dataset.id);if(!rec)return;try{if(mode==="api"&&!rec._local)await request("/innovation-records/"+rec.id,{method:"DELETE"});else{const rows=localRows(key);rows.splice(Number(btn.dataset.id),1);localStorage.setItem(localKey(key),JSON.stringify(rows));}await load();}catch(e){status.textContent=e.message;} }));
    }
    async function load(){
      try{if(accessToken){const data=await request("/innovation-records?module_key="+encodeURIComponent(key));records=data;setMode("api");status.textContent="Сервертэй холбогдсон · "+data.length+" бүртгэл";}else{records=localRows(key).map((values,i)=>({_local:true,id:String(i),values,status:values[values.length-1]||"new"}));setMode("local");status.textContent="Токен оруулаагүй · локал туршилтын өгөгдөл";}draw();}
      catch(e){records=localRows(key).map((values,i)=>({_local:true,id:String(i),values,status:"local"}));setMode("local");status.textContent="API холболт амжилтгүй: "+e.message+" · локал горим";draw();}
    }
    wrap.querySelector(".innovation-connect").addEventListener("click",async()=>{const base=wrap.querySelector(".innovation-api").value.trim();if(base)window.OT_UNION_CONFIG={...(window.OT_UNION_CONFIG||{}),apiBase:base};accessToken=wrap.querySelector(".innovation-token").value.trim();if(!accessToken){status.textContent="Токен оруулна уу.";return;}try{await request("/status");await load();}catch(e){status.textContent="Холболт амжилтгүй: "+e.message;}});
    wrap.querySelector(".innovation-refresh").addEventListener("click",load);
    wrap.querySelector("form").addEventListener("submit",async e=>{e.preventDefault();const values=[...new FormData(e.currentTarget).values()].map(x=>String(x).trim());const payload={};m.fields.slice(1).forEach((field,i)=>payload[field]=values[i+1]||"");const title=values[0];try{if(accessToken&&mode==="api"){await request("/innovation-records",{method:"POST",body:JSON.stringify({module_key:key,title,status:values.at(-1)||"new",payload})});}else{const rows=localRows(key);rows.unshift(values);localStorage.setItem(localKey(key),JSON.stringify(rows));}e.currentTarget.reset();await load();}catch(err){status.textContent="Хадгалж чадсангүй: "+err.message;}});
    load();return true;
  }
  window.OTUnionInnovation={render,modules};
})();