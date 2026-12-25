import { useCallback, useMemo, useState, type FormEvent } from "react";
import { FilePlus2, Search, Filter, CalendarClock, FileText, X, CheckCircle2, RefreshCw, ShieldAlert } from "lucide-react";

type Direction = "incoming" | "outgoing" | "internal";
type ApiStatus = "registered" | "in_progress" | "waiting_reply" | "closed";
type DocumentRow = {
  id: string; document_id: string; direction: Direction; subject: string;
  organization: string | null; created_at: string; due_at: string | null;
  owner_subject: string | null; status: ApiStatus; classification: string;
};
const API=(import.meta.env.VITE_API_BASE_URL||"").replace(/\\/$/,"");
const directions:Record<Direction,string>={incoming:"Ирсэн",outgoing:"Явсан",internal:"Дотоод"};
const statuses:Record<ApiStatus,string>={registered:"Бүртгэсэн",in_progress:"Шийдвэрлэж байна",waiting_reply:"Хариу хүлээж байна",closed:"Хаасан"};

export default function DocumentsModule() {
  const [rows,setRows]=useState<DocumentRow[]>([]);
  const [token,setToken]=useState("");
  const [showForm,setShowForm]=useState(false);
  const [query,setQuery]=useState("");
  const [filter,setFilter]=useState("Бүгд");
  const [direction,setDirection]=useState<Direction>("incoming");
  const [subject,setSubject]=useState("");
  const [organization,setOrganization]=useState("");
  const [documentId,setDocumentId]=useState("");
  const [owner,setOwner]=useState("");
  const [dueDate,setDueDate]=useState("");
  const [classification,setClassification]=useState("internal");
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [notice,setNotice]=useState("");

  const request=useCallback(async(path:string,init:RequestInit={})=>{
    if(!API)throw new Error("VITE_API_BASE_URL тохируулаагүй байна.");
    if(!token.trim())throw new Error("Эрх бүхий access token оруулна уу.");
    const response=await fetch(API+path,{...init,headers:{"Content-Type":"application/json",Authorization:"Bearer "+token.trim(),...(init.headers||{})}});
    if(!response.ok){let detail="API хүсэлт амжилтгүй ("+response.status+")";try{const data=await response.json();detail=data.detail||detail;}catch{}throw new Error(detail);}
    return response.status===204?null:response.json();
  },[token]);

  const load=useCallback(async()=>{
    setLoading(true);setError("");setNotice("");
    try{const data=await request("/documents?limit=200");setRows(Array.isArray(data)?data:[]);setNotice("Серверээс баримтын бүртгэл амжилттай татлаа.");}
    catch(e){setError(e instanceof Error?e.message:"Баримтын жагсаалт татахад алдаа гарлаа.");}
    finally{setLoading(false);}
  },[request]);

  const visible=useMemo(()=>rows.filter(row=>{
    const text=[row.document_id,row.subject,row.organization||"",row.owner_subject||""].join(" ").toLowerCase();
    return text.includes(query.toLowerCase())&&(filter==="Бүгд"||statuses[row.status]===filter);
  }),[rows,query,filter]);
  const counts={total:rows.length,waiting:rows.filter(r=>r.status==="waiting_reply").length,active:rows.filter(r=>r.status==="in_progress").length,closed:rows.filter(r=>r.status==="closed").length};

  async function registerDocument(event:FormEvent<HTMLFormElement>){
    event.preventDefault();setError("");setNotice("");
    try{
      await request("/documents",{method:"POST",body:JSON.stringify({
        document_id:documentId.trim(),direction,document_type:"correspondence",classification,
        subject:subject.trim(),organization:organization.trim()||null,owner_subject:owner.trim()||null,
        due_at:dueDate?new Date(dueDate+"T23:59:00+08:00").toISOString():null
      })});
      setSubject("");setOrganization("");setDocumentId("");setOwner("");setDueDate("");setShowForm(false);
      setNotice("Баримтыг серверийн бүртгэлд хадгаллаа.");await load();
    }catch(e){setError(e instanceof Error?e.message:"Баримт хадгалахад алдаа гарлаа.");}
  }
  async function updateStatus(id:string,status:ApiStatus){
    setError("");setNotice("");
    try{await request("/documents/"+id+"/status",{method:"PATCH",body:JSON.stringify({status})});setRows(current=>current.map(row=>row.id===id?{...row,status}:row));setNotice("Баримтын төлөв шинэчлэгдлээ.");}
    catch(e){setError(e instanceof Error?e.message:"Төлөв шинэчлэхэд алдаа гарлаа.");}
  }

  return <section className="documents-view">
    <div className="documents-heading">
      <div><div className="eyebrow">DOCUMENT CONTROL</div><h1>Бичиг баримтын удирдлага</h1><p>Ирсэн, явсан болон дотоод баримтын бүртгэл, хариуцах эзэн, хугацаа, шийдвэрлэлтийг серверийн API-аар удирдана.</p></div>
      <div className="document-form-actions"><button className="secondary-button" onClick={()=>void load()} disabled={loading}><RefreshCw size={15}/> Шинэчлэх</button><button className="primary-button" onClick={()=>{setShowForm(!showForm);setNotice("");}}><FilePlus2 size={16}/>{showForm?"Форм хаах":"Шинэ бичиг бүртгэх"}</button></div>
    </div>
    <div className="document-form">
      <label>Эрх бүхий API access token<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Token — зөвхөн энэ дэлгэцийн санах ойд"/></label>
      <div className="document-form-actions"><button className="primary-button" onClick={()=>void load()} disabled={loading}><RefreshCw size={15}/>{loading?"Уншиж байна":"Серверээс бүртгэл татах"}</button><span className="module-footnote">Token-ийг хадгалахгүй. Нэвтрэх/OIDC тохиргоог орлохгүй.</span></div>
    </div>
    {error&&<div className="demo-warning"><ShieldAlert size={17}/><span>{error}</span></div>}
    {notice&&<div className="document-success"><CheckCircle2 size={16}/>{notice}</div>}
    {showForm&&<form className="document-form" onSubmit={registerDocument}>
      <h2>Шинэ баримтын бүртгэл</h2>
      <div className="document-fields">
        <label>Бүртгэлийн дугаар<input required value={documentId} onChange={e=>setDocumentId(e.target.value)} placeholder="ИР-2026-001"/></label>
        <label>Баримтын төрөл<select value={direction} onChange={e=>setDirection(e.target.value as Direction)}><option value="incoming">Ирсэн</option><option value="outgoing">Явсан</option><option value="internal">Дотоод</option></select></label>
        <label>Нууцлалын ангилал<select value={classification} onChange={e=>setClassification(e.target.value)}><option value="public">Нээлттэй</option><option value="internal">Дотоод</option><option value="confidential">Нууц</option><option value="restricted">Хязгаарлагдмал</option></select></label>
        <label>Байгууллага<input value={organization} onChange={e=>setOrganization(e.target.value)} placeholder="Илгээгч / хүлээн авагч"/></label>
        <label className="wide">Гарчиг / товч утга<input required value={subject} onChange={e=>setSubject(e.target.value)} placeholder="Баримтын агуулга"/></label>
        <label>Хариуцах ажилтны эрхийн ID<input value={owner} onChange={e=>setOwner(e.target.value)} placeholder="OIDC subject"/></label>
        <label>Хариу өгөх хугацаа<input type="date" value={dueDate} onChange={e=>setDueDate(e.target.value)}/></label>
      </div>
      <div className="document-form-actions"><button type="button" className="secondary-button" onClick={()=>setShowForm(false)}><X size={15}/> Болих</button><button type="submit" className="primary-button">Серверт хадгалах</button></div>
    </form>}
    <div className="document-stats"><div><span>Нийт баримт</span><strong>{counts.total}</strong></div><div><span>Хариу хүлээж байна</span><strong>{counts.waiting}</strong></div><div><span>Шийдвэрлэж байна</span><strong>{counts.active}</strong></div><div><span>Хаасан</span><strong>{counts.closed}</strong></div></div>
    <div className="document-tools"><div className="document-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Дугаар, гарчиг, байгууллага, ажилтнаар хайх"/></div><label className="document-filter"><Filter size={15}/><select value={filter} onChange={e=>setFilter(e.target.value)}><option>Бүгд</option>{Object.values(statuses).map(value=><option key={value}>{value}</option>)}</select></label></div>
    <div className="document-table-wrap"><table className="document-table"><thead><tr><th>Бүртгэлийн дугаар</th><th>Баримтын мэдээлэл</th><th>Огноо / хугацаа</th><th>Хариуцах эзэн</th><th>Төлөв</th></tr></thead><tbody>
      {visible.map(row=><tr key={row.id}><td><strong>{row.document_id}</strong><small>{directions[row.direction]}</small></td><td><strong>{row.subject}</strong><small>{row.organization||"—"}</small></td><td><span>{new Date(row.created_at).toLocaleDateString("mn-MN")}</span><small><CalendarClock size={12}/> Дуусах: {row.due_at?new Date(row.due_at).toLocaleDateString("mn-MN"):"Тодорхойгүй"}</small></td><td>{row.owner_subject||"—"}</td><td><select className={`doc-status ${row.status==="closed"?"closed":row.status==="waiting_reply"?"waiting":""}`} value={row.status} onChange={e=>void updateStatus(row.id,e.target.value as ApiStatus)}>{Object.entries(statuses).map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></td></tr>)}
      {visible.length===0&&<tr><td colSpan={5} className="document-empty">Серверийн бүртгэлд тохирох баримт олдсонгүй. Эхлээд access token-оор холбогдоно уу.</td></tr>}
    </tbody></table></div>
    <p className="module-footnote">Энэ хувилбар серверийн бүртгэл, төлөв, нууцлалын ангилал, эрхийн хяналттай API-г ашиглана. Файл хавсаргах/татах endpoint энэ холболтод хараахан нэмэгдээгүй; баримтын хувилбарын API тусдаа шалгалт шаардлагатай.</p>
  </section>;
}
