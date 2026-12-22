import { useMemo, useState, type FormEvent } from "react";
import { AlertTriangle, Plus, Search, ShieldCheck, Clock3, RefreshCw, CheckCircle2 } from "lucide-react";

type Incident = {
 id:string; occurred_at:string; location:string; category:string; description:string;
 severity:string; status:string; confidentiality:string;
};
const API=(import.meta.env.VITE_API_BASE_URL||"").replace(/\\/$/,"");
const categoryLabel:Record<string,string>={slip_trip_fall:"Хальтиргаа, мөстөлт",vehicle:"Тээврийн хэрэгсэл",equipment:"Тоног төхөөрөмж",ergonomics:"Эргономик",chemical:"Химийн бодис",environment:"Орчны нөхцөл",near_miss:"Осолд дөхсөн тохиолдол",other:"Бусад"};
const severityLabel:Record<string,string>={low:"Бага",medium:"Дунд",high:"Өндөр",critical:"Ноцтой"};
const statusLabel:Record<string,string>={received:"Шинээр бүртгэсэн",triage:"Шалгаж байна",action_pending:"Арга хэмжээ хүлээгдэж байна",resolved:"Шийдвэрлэсэн",closed:"Хаасан"};
const categoryValue:Record<string,string>={"Хальтиргаа, мөстөлт":"slip_trip_fall","Тээврийн хэрэгсэл":"vehicle","Тоног төхөөрөмж":"equipment","Эргономик":"ergonomics","Химийн бодис":"chemical","Орчны нөхцөл":"environment","Осолд дөхсөн тохиолдол":"near_miss","Бусад":"other"};
const severityValue:Record<string,string>={"Бага":"low","Дунд":"medium","Өндөр":"high","Ноцтой":"critical"};

export default function SafetyModule(){
 const [token,setToken]=useState(""); const [rows,setRows]=useState<Incident[]>([]);
 const [query,setQuery]=useState(""); const [show,setShow]=useState(false);
 const [date,setDate]=useState(new Date().toISOString().slice(0,10));
 const [area,setArea]=useState(""); const [category,setCategory]=useState("Хальтиргаа, мөстөлт");
 const [description,setDescription]=useState(""); const [severity,setSeverity]=useState("Дунд");
 const [confidentiality,setConfidentiality]=useState("standard");
 const [busy,setBusy]=useState(false); const [error,setError]=useState(""); const [notice,setNotice]=useState("");
 const visible=useMemo(()=>rows.filter(x=>(x.location+" "+x.category+" "+x.description).toLowerCase().includes(query.toLowerCase())),[rows,query]);
 const headers={Authorization:"Bearer "+token.trim(),"Content-Type":"application/json"};
 async function load(){
  if(!API||!token.trim()){setError("VITE_API_BASE_URL болон эрх бүхий нэвтрэлтийн токен шаардлагатай.");return}
  setBusy(true);setError("");setNotice("");
  try{const r=await fetch(API+"/safety-incidents",{headers:{Authorization:headers.Authorization}});
   if(!r.ok)throw new Error(r.status===403?"ХАБЭА мэдээлэл харах эрх хүрэлцэхгүй.":r.status===401?"Токен хүчингүй эсвэл хугацаа дууссан.":"Мэдээлэл татахад алдаа гарлаа ("+r.status+")");
   const data=await r.json();setRows(data);setNotice("Серверээс бүртгэлүүдийг шинэчиллээ.");
  }catch(e){setError(e instanceof Error?e.message:"Сервертэй холбогдож чадсангүй.")}finally{setBusy(false)}
 }
 async function add(e:FormEvent){
  e.preventDefault();
  if(!API||!token.trim()){setError("API хаяг болон эрх бүхий токен шаардлагатай.");return}
  setBusy(true);setError("");setNotice("");
  try{const r=await fetch(API+"/safety-incidents",{method:"POST",headers,body:JSON.stringify({
    occurred_at:new Date(date+"T00:00:00").toISOString(),location:area.trim(),category:categoryValue[category],
    severity:severityValue[severity],description:description.trim(),confidentiality
   })});
   if(!r.ok)throw new Error(r.status===403?"Осол бүртгэх эрх хүрэлцэхгүй.":r.status===401?"Токен хүчингүй эсвэл хугацаа дууссан.":"Бүртгэл хадгалж чадсангүй ("+r.status+")");
   setArea("");setDescription("");setShow(false);setNotice("Тохиолдлыг серверт бүртгэлээ.");await load();
  }catch(e){setError(e instanceof Error?e.message:"Серверийн алдаа")}finally{setBusy(false)}
 }
 async function advance(item:Incident){
  const next:Record<string,string>={received:"triage",triage:"action_pending",action_pending:"resolved",resolved:"closed"};
  const status=next[item.status];if(!status)return;
  setBusy(true);setError("");setNotice("");
  try{const r=await fetch(API+"/safety-incidents/"+item.id+"/status",{method:"PATCH",headers,body:JSON.stringify({status})});
   if(!r.ok)throw new Error(r.status===403?"Төлөв өөрчлөх эрх хүрэлцэхгүй.":"Төлөв шинэчилж чадсангүй ("+r.status+")");
   const updated=await r.json();setRows(p=>p.map(x=>x.id===item.id?updated:x));setNotice("Төлөвийг серверт шинэчиллээ.");
  }catch(e){setError(e instanceof Error?e.message:"Серверийн алдаа")}finally{setBusy(false)}
 }
 return <section className="workspace-view">
  <div className="workspace-heading"><div><div className="eyebrow">HEALTH · SAFETY · ENVIRONMENT</div><h1>ХАБЭА, эрсдэл ба ослын бүртгэл</h1><p>Аюул, осол, осолд дөхсөн тохиолдол болон залруулах арга хэмжээний бүртгэл.</p></div><button className="primary-button" disabled={busy} onClick={()=>{setShow(!show);setError("");}}><Plus size={16}/>{show?"Хаах":"Тохиолдол бүртгэх"}</button></div>
  <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Аюулгүй ажиллагааны чухал сануулга</strong><p>Энэ модуль нь компанийн батлагдсан шуурхай мэдээлэх суваг, яаралтай тусламж, хуульд заасан ослын бүртгэл, мөрдөн шалгах ажиллагааг орлохгүй. Бодит аюул, ослыг албан ёсны сувгаар нэн даруй мэдээлнэ.</p></div></div>
  <div className="analytics-warning"><AlertTriangle size={18}/><span>Нууцлалтай мэдээлэлд зөвхөн эрх бүхий хэрэглэгч нэвтэрнэ. Нууцлалын түвшинг зөвхөн байгууллагын баталсан журмаар сонгоно.</span></div>
  <div className="engagement-connect"><label>API эрхийн токен<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Нэвтрэлтийн үйлчилгээний токен"/></label><button className="secondary-button" disabled={busy||!token.trim()} onClick={load}><RefreshCw size={15}/>Бүртгэл шинэчлэх</button></div>
  {error&&<div className="engagement-error"><AlertTriangle size={17}/>{error}</div>}{notice&&<div className="engagement-success"><CheckCircle2 size={17}/>{notice}</div>}
  {show&&<form className="document-form" onSubmit={add}><h2>Аюул / тохиолдлын мэдээлэл</h2><div className="document-fields">
   <label>Огноо<input type="date" required value={date} onChange={e=>setDate(e.target.value)}/></label>
   <label>Байршил<input required maxLength={180} value={area} onChange={e=>setArea(e.target.value)} placeholder="Талбай, хэсэг, байршил"/></label>
   <label>Ангилал<select value={category} onChange={e=>setCategory(e.target.value)}>{Object.keys(categoryValue).map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Эрсдэлийн түвшин<select value={severity} onChange={e=>setSeverity(e.target.value)}>{Object.keys(severityValue).map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Нууцлал<select value={confidentiality} onChange={e=>setConfidentiality(e.target.value)}><option value="standard">Ердийн</option><option value="restricted">Хязгаарлагдмал</option></select></label>
   <label className="wide">Тайлбар<textarea required minLength={5} maxLength={2000} rows={4} value={description} onChange={e=>setDescription(e.target.value)} placeholder="Ажиглагдсан аюул, болсон үйл явдал, авах шаардлагатай арга хэмжээ"/></label>
  </div><div className="document-form-actions"><button type="submit" className="primary-button" disabled={busy||!token.trim()}>{busy?"Илгээж байна":"Серверт бүртгэх"}</button></div></form>}
  <div className="document-stats"><div><span>Нийт бүртгэл</span><strong>{rows.length}</strong></div><div><span>Өндөр эрсдэл</span><strong>{rows.filter(x=>x.severity==="high"||x.severity==="critical").length}</strong></div><div><span>Нээлттэй</span><strong>{rows.filter(x=>x.status!=="closed").length}</strong></div><div><span>Хаасан</span><strong>{rows.filter(x=>x.status==="closed").length}</strong></div></div>
  <div className="document-tools"><div className="document-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Байршил, ангилал, тайлбараар хайх"/></div></div>
  {visible.length===0?<p className="engagement-empty">{token.trim()?"Бүртгэл алга эсвэл хайлтад тохирох мэдээлэл олдсонгүй.":"Серверийн мэдээллийг харахын тулд эрхийн токеноо оруулж бүртгэл шинэчилнэ үү."}</p>:<div className="review-list">{visible.map(x=><article className="review-item" key={x.id}><div className="review-item-head"><strong>{categoryLabel[x.category]||x.category}</strong><span>{severityLabel[x.severity]||x.severity} эрсдэл</span></div><p>{x.description}</p><small><Clock3 size={13}/> {new Date(x.occurred_at).toLocaleDateString("mn-MN")} · {x.location}</small><div className="form-actions"><span>{statusLabel[x.status]||x.status}</span><button className="secondary-button" disabled={busy||x.status==="closed"||!token.trim()} onClick={()=>advance(x)}>{busy?"Түр хүлээнэ үү":"Төлөв ахиулах"}</button></div></article>)}</div>}
  <p className="module-footnote">Серверийн API: {API?API+"/safety-incidents":"VITE_API_BASE_URL тохируулаагүй"}. Бодит ашиглалтад нэвтрэлтийн үйлчилгээ, эрхийн бодлого, аюулгүй файл хадгалалт, хадгалалтын хугацаа болон ХАБЭА-ийн албан ёсны процессын нийцлийг тусад нь баталгаажуулна.</p>
 </section>;
}
