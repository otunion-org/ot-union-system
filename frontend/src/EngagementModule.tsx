import { useEffect, useMemo, useState } from "react";
import { Activity, AlertCircle, CheckCircle2, Clock3, RefreshCw, ShieldCheck } from "lucide-react";

type Summary = { approved_events:number; pending_events:number; total_points:number; scoring_active:boolean; message:string };
type Event = { id:string; event_type:string; source:string; occurred_at:string; status:string; points_awarded:number; review_note:string|null };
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
    <div className="engagement-table-wrap"><table><thead><tr><th>Үйл ажиллагаа</th><th>Огноо</th><th>Төлөв</th></tr></thead><tbody>{visible.map(ev=><tr key={ev.id}><td>{labels[ev.event_type]||ev.event_type}</td><td>{new Date(ev.occurred_at).toLocaleDateString("mn-MN")}</td><td><span className={"engagement-status "+ev.status}>{ev.status==="approved"?"Баталгаажсан":ev.status==="pending"?"Хүлээгдэж буй":"Татгалзсан"}</span></td></tr>)}{visible.length===0&&<tr><td colSpan={3} className="engagement-empty">{connected?"Сонгосон хугацаанд бүртгэл алга.":"Холболт хийсний дараа мэдээлэл харагдана."}</td></tr>}</tbody></table></div>
    <p className="engagement-footnote">{summary?.message||"Бодит мэдээлэл зөвхөн баталгаажсан нэвтрэлт болон Hub холболтын дараа харагдана."}</p>
  </section>
}
