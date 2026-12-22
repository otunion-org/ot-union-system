import { useEffect, useMemo, useState } from "react";
import { Activity, AlertCircle, CheckCircle2, Clock3, RefreshCw, ShieldCheck } from "lucide-react";

type Summary = { approved_events:number; pending_events:number; total_points:number; scoring_active:boolean; message:string };
type Event = { id:string; event_type:string; source:string; occurred_at:string; status:string; points_awarded:number; review_note:string|null };
type Management = { approved_events:number; pending_events:number; rejected_events:number; circle_breakdown:{circle_id:string|null;circle_name:string;approved_events:number;pending_events:number;rejected_events:number}[] };
type PendingEvent = Event & { member_id:string };
const API = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const labels: Record<string,string> = {
  poll_participation:"Санал асуулгад оролцсон", information_acknowledged:"Мэдээлэлтэй танилцсан",
  meeting_attendance:"Хуралд оролцсон", training_attendance:"Сургалтад оролцсон",
  suggestion_accepted:"Санал хэрэгжсэн", survey_completed:"Судалгаа бөглөсөн", volunteer_activity:"Сайн дурын ажил"
};

export default function EngagementModule() {
  const [summary,setSummary]=useState<Summary|null>(null);
  const [events,setEvents]=useState<Event[]>([]);
  const [token,setToken]=useState("");
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [connected,setConnected]=useState(false);
  const [management,setManagement]=useState<Management|null>(null);
  const [managementError,setManagementError]=useState("");
  const [pending,setPending]=useState<PendingEvent[]>([]);
  const [reviewNotes,setReviewNotes]=useState<Record<string,string>>({});
  const [reviewError,setReviewError]=useState("");
  const [period,setPeriod]=useState("quarter");
  const dates=useMemo(()=>{
    const end=new Date(); const start=new Date(end);
    if(period==="year"){start.setMonth(0,1)} else {start.setMonth(Math.floor(start.getMonth()/3)*3,1)}
    start.setHours(0,0,0,0); end.setHours(23,59,59,999);
    return {start:start.toISOString(),end:end.toISOString()};
  },[period]);
  async function load(){
    if(!API || !token.trim()){setError("API хаяг эсвэл эрхийн токен тохируулаагүй байна.");return}
    setBusy(true);setError("");
    try {
      const headers={Authorization:"Bearer "+token.trim()};
      const [s,e]=await Promise.all([
        fetch(API+"/engagement/me",{headers}),
        fetch(API+"/engagement/me/events?limit=100",{headers})
      ]);
      if(!s.ok||!e.ok) throw new Error("Серверээс мэдээлэл авах боломжгүй ("+Math.max(s.status,e.status)+"). Нэвтрэх эрх болон API тохиргоог шалгана уу.");
      setSummary(await s.json());setEvents(await e.json());setConnected(true);
    } catch(err){setConnected(false);setError(err instanceof Error?err.message:"Холболтын алдаа")}
    finally{setBusy(false)}
  }
  async function loadManagement(){
    if(!API||!token.trim()){setManagementError("API хаяг болон эрхийн токен шаардлагатай.");return}
    setBusy(true);setManagementError("");
    try{const q=new URLSearchParams({period_start:dates.start,period_end:dates.end});const response=await fetch(API+"/engagement/reports/management?"+q,{headers:{Authorization:"Bearer "+token.trim()}});if(!response.ok)throw new Error("Удирдлагын тайлан авах эрхгүй эсвэл серверийн алдаа ("+response.status+")");setManagement(await response.json())}catch(err){setManagementError(err instanceof Error?err.message:"Тайлан татахад алдаа гарлаа")}finally{setBusy(false)}
  }
  async function loadPending(){
    if(!API||!token.trim()){setReviewError("API болон эрхийн токен шаардлагатай.");return}
    setBusy(true);setReviewError("");
    try{const response=await fetch(API+"/engagement/events/pending?limit=100",{headers:{Authorization:"Bearer "+token.trim()}});if(!response.ok)throw new Error("Баталгаажуулах эрхгүй эсвэл серверийн алдаа ("+response.status+")");setPending(await response.json())}catch(err){setReviewError(err instanceof Error?err.message:"Бүртгэл татахад алдаа гарлаа")}finally{setBusy(false)}
  }
  async function reviewEvent(eventId:string,decision:"approved"|"rejected"){
    const note=(reviewNotes[eventId]||"").trim();if(note.length<3){setReviewError("Шийдвэрийн тайлбарыг 3-аас доошгүй тэмдэгтээр бичнэ үү.");return}
    setBusy(true);setReviewError("");
    try{const response=await fetch(API+"/engagement/events/"+eventId+"/review",{method:"POST",headers:{Authorization:"Bearer "+token.trim(),"Content-Type":"application/json"},body:JSON.stringify({decision,note})});if(!response.ok)throw new Error("Шийдвэр хадгалагдсангүй ("+response.status+"). Та өөрийн оруулсан бүртгэлийг батлах боломжгүй.");setPending(items=>items.filter(item=>item.id!==eventId));await loadManagement()}catch(err){setReviewError(err instanceof Error?err.message:"Баталгаажуулахад алдаа гарлаа")}finally{setBusy(false)}
  }
  useEffect(()=>{setSummary(null);setEvents([]);setConnected(false)},[]);
  const visible=events.filter(x=>{const d=new Date(x.occurred_at);return d>=new Date(dates.start)&&d<=new Date(dates.end)});
  return <section className="engagement-view">
    <div className="engagement-heading"><div><div className="eyebrow">MEMBER ENGAGEMENT</div><h1>Гишүүний идэвх, оролцоо</h1><p>OT Union Hub-тай холбогдсон гишүүний баталгаажсан оролцооны бүртгэл.</p></div><span className={"connection-pill "+(connected?"online":"offline")}>{connected?"Холбогдсон":"Холболт хүлээгдэж байна"}</span></div>
    <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Нууцлал ба шударга үнэлгээ</strong><p>Зөвхөн өөрийн мэдээллийг харуулна. Онооны журам батлагдаагүй тул оноо олгохгүй; идэвхгүй байдал нь гишүүний эрхэд нөлөөлөхгүй.</p></div></div>
    <div className="engagement-connect"><label>API эрхийн токен<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Нэвтрэлтийн үйлчилгээний токен"/></label><button className="primary-button" disabled={busy||!token.trim()} onClick={load}><RefreshCw size={15}/>{busy?"Уншиж байна":"Мэдээлэл шинэчлэх"}</button><small>Токеныг хадгалахгүй. Энэ дэлгэцээс гадуур дамжуулахгүй. Үйлдвэрлэлийн хувилбарт SSO нэвтрэлтийн урсгалаар солино.</small></div>
    {error&&<div className="engagement-error"><AlertCircle size={17}/>{error}</div>}
    <div className="engagement-stats">
      <article><CheckCircle2/><span>Баталгаажсан</span><strong>{summary?.approved_events??"—"}</strong></article>
      <article><Clock3/><span>Хүлээгдэж буй</span><strong>{summary?.pending_events??"—"}</strong></article>
      <article><Activity/><span>Оноо</span><strong>{summary?.scoring_active?summary.total_points:"Идэвхгүй"}</strong></article>
    </div>
    <div className="engagement-list-head"><div><h2>Оролцооны түүх</h2><p>Бүртгэл бүрийн төлөв, эх сурвалж, огноо</p></div><select value={period} onChange={e=>setPeriod(e.target.value)}><option value="quarter">Энэ улирал</option><option value="year">Энэ жил</option></select></div>
    <div className="management-report-action"><button className="secondary-button" disabled={busy||!token.trim()} onClick={loadManagement}>Удирдлагын тайлан татах</button><span>Зөвхөн engagement:reports:read эрхтэй хэрэглэгчид</span></div>
    {managementError&&<div className="engagement-error">{managementError}</div>}
    {management&&<section className="circle-report"><h2>Тойрог тус бүрийн нэгтгэл</h2><div className="circle-report-summary">Баталгаажсан: {management.approved_events} · Хүлээгдэж буй: {management.pending_events} · Татгалзсан: {management.rejected_events}</div>{management.circle_breakdown.length===0?<p>Сонгосон хугацаанд бүртгэл алга.</p>:management.circle_breakdown.map(row=><div className="circle-report-row" key={row.circle_id||"unassigned"}><strong>{row.circle_name}</strong><span>Баталгаажсан {row.approved_events}</span><span>Хүлээгдэж буй {row.pending_events}</span><span>Татгалзсан {row.rejected_events}</span></div>)}</section>}
    <div className="review-queue"><div className="engagement-list-head"><div><h2>Баталгаажуулах хүсэлт</h2><p>Эрх бүхий хянагчийн шийдвэр, тайлбарын хамт</p></div><button className="secondary-button" disabled={busy||!token.trim()} onClick={loadPending}>Хүсэлтүүд татах</button></div>{reviewError&&<div className="engagement-error">{reviewError}</div>}{pending.length===0?<p className="engagement-empty">Хүсэлт татсаны дараа хүлээгдэж буй бүртгэлүүд энд харагдана.</p>:pending.map(item=><article className="review-item" key={item.id}><strong>{labels[item.event_type]||item.event_type}</strong><span>{new Date(item.occurred_at).toLocaleString("mn-MN")} · {item.source}</span><textarea value={reviewNotes[item.id]||""} onChange={e=>setReviewNotes(old=>({...old,[item.id]:e.target.value}))} placeholder="Батлах эсвэл татгалзах үндэслэл (заавал)"/><div><button className="primary-button" disabled={busy} onClick={()=>reviewEvent(item.id,"approved")}>Батлах</button><button className="danger-button" disabled={busy} onClick={()=>reviewEvent(item.id,"rejected")}>Татгалзах</button></div></article>)}</div>
    <div className="engagement-table-wrap"><table><thead><tr><th>Үйл ажиллагаа</th><th>Огноо</th><th>Төлөв</th></tr></thead><tbody>{visible.map(ev=><tr key={ev.id}><td>{labels[ev.event_type]||ev.event_type}</td><td>{new Date(ev.occurred_at).toLocaleDateString("mn-MN")}</td><td><span className={"engagement-status "+ev.status}>{ev.status==="approved"?"Баталгаажсан":ev.status==="pending"?"Хүлээгдэж буй":"Татгалзсан"}</span></td></tr>)}{visible.length===0&&<tr><td colSpan={3} className="engagement-empty">{connected?"Сонгосон хугацаанд бүртгэл алга.":"Холболт хийсний дараа мэдээлэл харагдана."}</td></tr>}</tbody></table></div>
    <p className="engagement-footnote">{summary?.message||"Бодит мэдээлэл зөвхөн баталгаажсан нэвтрэлт болон Hub холболтын дараа харагдана."}</p>
  </section>
}
