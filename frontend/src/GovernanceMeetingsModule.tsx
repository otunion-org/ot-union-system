import { useCallback, useEffect, useState, type FormEvent } from "react";
import { CalendarDays, Plus, RefreshCw, ShieldAlert, CheckCircle2, Clock3 } from "lucide-react";

type Meeting = {
  id: string; meeting_number: string; meeting_type: string; convening_body: string;
  title: string; scheduled_at: string; held_at: string | null; status: string;
};
const API = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const statusLabel: Record<string,string> = { planned:"Төлөвлөсөн", held:"Хуралдсан", postponed:"Хойшилсон", cancelled:"Цуцалсан" };
const typeLabel: Record<string,string> = { governing_body:"Тэргүүлэгчдийн хурал", circle:"Тойргийн хурал", working_group:"Ажлын хэсэг" };

export default function GovernanceMeetingsModule() {
  const [token,setToken]=useState("");
  const [rows,setRows]=useState<Meeting[]>([]);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [notice,setNotice]=useState("");
  const [show,setShow]=useState(false);
  const [number,setNumber]=useState("");
  const [kind,setKind]=useState("governing_body");
  const [body,setBody]=useState("Оюу Толгой ХХК-ийн орон нутгийн ажилчдын ҮЭ-ийн хороо");
  const [title,setTitle]=useState("");
  const [scheduled,setScheduled]=useState("");

  const request=useCallback(async(path:string,init:RequestInit={})=>{
    if(!API) throw new Error("VITE_API_BASE_URL тохируулаагүй байна. Backend API хаягийг тохируулсны дараа холбогдоно.");
    if(!token.trim()) throw new Error("Удирдлагын эрх бүхий access token оруулна уу.");
    const response=await fetch(API+path,{...init,headers:{ "Content-Type":"application/json",Authorization:"Bearer "+token.trim(),...(init.headers||{}) }});
    if(!response.ok){let detail="API хүсэлт амжилтгүй ("+response.status+")";try{const data=await response.json();detail=data.detail||detail;}catch{}throw new Error(detail);}
    return response.status===204?null:response.json();
  },[token]);

  const load=useCallback(async()=>{
    setLoading(true);setError("");setNotice("");
    try{const data=await request("/governance/meetings?limit=100");setRows(Array.isArray(data)?data:[]);}
    catch(e){setError(e instanceof Error?e.message:"Хурлын мэдээлэл татахад алдаа гарлаа.");}
    finally{setLoading(false);}
  },[request]);

  useEffect(()=>{if(token.trim()) void load();},[token,load]);

  async function create(e:FormEvent){
    e.preventDefault();setLoading(true);setError("");setNotice("");
    try{
      await request("/governance/meetings",{method:"POST",body:JSON.stringify({
        meeting_number:number.trim(),meeting_type:kind,convening_body:body.trim(),
        title:title.trim(),scheduled_at:new Date(scheduled).toISOString()
      })});
      setNumber("");setTitle("");setShow(false);setNotice("Хурлын бүртгэл серверт амжилттай хадгалагдлаа.");await load();
    }catch(err){setError(err instanceof Error?err.message:"Хурлын бүртгэл хадгалж чадсангүй.");}
    finally{setLoading(false);}
  }

  async function updateStatus(id:string,status:"held"|"postponed"|"cancelled"){
    setLoading(true);setError("");setNotice("");
    try{await request("/governance/meetings/"+id+"/status",{method:"PATCH",body:JSON.stringify({status})});setNotice("Хурлын төлөв серверт шинэчлэгдлээ.");await load();}
    catch(err){setError(err instanceof Error?err.message:"Төлөв шинэчилж чадсангүй.");}
    finally{setLoading(false);}
  }

  return <section className="documents-view">
    <div className="documents-heading"><div><div className="eyebrow">OT UNION · GOVERNANCE</div><h1>Тэргүүлэгчдийн хурал, уулзалт</h1><p>Хурлын хуваарь, бүртгэл, хуралдсан төлөвийг серверт хадгалж, байгууллагын аудитын мөртэй удирдана.</p></div><button className="primary-button" onClick={()=>setShow(v=>!v)} disabled={!API}>{show?"Хаах":<><Plus size={16}/> Шинэ хурал</>}</button></div>
    <div className="demo-warning"><ShieldAlert size={18}/><span>Зөвхөн эрх бүхий удирдлагын хэрэглэгч ашиглана. Access token-ийг энэ төхөөрөмжид хадгалахгүй. Хурлын тэмдэглэл болон шийдвэрийг тусдаа баримтжуулж баталгаажуулна.</span></div>
    <div className="document-form">
      <h2>Аюулгүй API холболт</h2>
      <div className="document-fields"><label className="wide">Удирдлагын access token<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Bearer token"/></label></div>
      <div className="document-form-actions"><button className="secondary-button" onClick={()=>void load()} disabled={loading||!token.trim()}><RefreshCw size={15}/> {loading?"Уншиж байна":"Серверээс татах"}</button></div>
      {!API&&<p className="module-footnote">API base URL тохируулагдаагүй тул сервертэй холбогдох боломжгүй.</p>}
    </div>
    {error&&<div className="analytics-warning" role="alert">{error}</div>}
    {notice&&<div className="document-success" role="status"><CheckCircle2 size={16}/>{notice}</div>}
    {show&&<form className="document-form" onSubmit={create}><h2>Шинэ хурлын бүртгэл</h2><div className="document-fields">
      <label>Хурлын дугаар<input required value={number} onChange={e=>setNumber(e.target.value)} placeholder="ТУЗ-2026/12"/></label>
      <label>Хурлын төрөл<select value={kind} onChange={e=>setKind(e.target.value)}><option value="governing_body">Тэргүүлэгчдийн хурал</option><option value="circle">Тойргийн хурал</option><option value="working_group">Ажлын хэсэг</option></select></label>
      <label className="wide">Зарлан хуралдуулагч<input required value={body} onChange={e=>setBody(e.target.value)}/></label>
      <label className="wide">Хурлын нэр<input required value={title} onChange={e=>setTitle(e.target.value)} placeholder="Хэлэлцэх асуудлын товч нэр"/></label>
      <label className="wide">Огноо, цаг<input required type="datetime-local" value={scheduled} onChange={e=>setScheduled(e.target.value)}/></label>
    </div><div className="document-form-actions"><button className="primary-button" type="submit" disabled={loading||!token.trim()}>Серверт хадгалах</button></div></form>}
    <div className="document-stats"><div><span>Нийт хурал</span><strong>{rows.length}</strong></div><div><span>Төлөвлөсөн</span><strong>{rows.filter(x=>x.status==="planned").length}</strong></div><div><span>Хуралдсан</span><strong>{rows.filter(x=>x.status==="held").length}</strong></div><div><span>Хойшилсон</span><strong>{rows.filter(x=>x.status==="postponed").length}</strong></div></div>
    <div className="review-list">{rows.map(m=><article className="review-item" key={m.id}>
      <div className="review-item-head"><strong><CalendarDays size={16}/> {m.title}</strong><span>{statusLabel[m.status]||m.status}</span></div>
      <p>{m.meeting_number} · {typeLabel[m.meeting_type]||m.meeting_type}</p>
      <small>{m.convening_body} · {new Date(m.scheduled_at).toLocaleString("mn-MN")}</small>
      {m.status==="planned"&&<div className="form-actions"><button className="secondary-button" disabled={loading} onClick={()=>void updateStatus(m.id,"held")}><CheckCircle2 size={15}/> Хуралдсан</button><button className="secondary-button" disabled={loading} onClick={()=>void updateStatus(m.id,"postponed")}><Clock3 size={15}/> Хойшлуулах</button><button className="danger-button" disabled={loading} onClick={()=>void updateStatus(m.id,"cancelled")}>Цуцлах</button></div>}
    </article>)}</div>
    {!loading&&token.trim()&&rows.length===0&&!error&&<p className="empty-state">Серверт бүртгэлтэй хурал одоогоор алга.</p>}
  </section>;
}
