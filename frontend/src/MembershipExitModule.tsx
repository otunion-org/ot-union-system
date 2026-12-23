import { useState } from "react";
import { AlertCircle, CheckCircle2, Clock3, RefreshCw, ShieldCheck } from "lucide-react";

type ExitRequest = { id:string; reason:string; status:string; created_at:string; review_note:string|null };
const API=(import.meta.env.VITE_API_BASE_URL||"").replace(/\/$/,"");
const statusLabel:Record<string,string>={pending:"Хянагдаж байна",approved_pending_hub_sync:"Зөвшөөрсөн · Hub синк хүлээгдэж байна",rejected:"Татгалзсан",withdrawn:"Буцаасан",hub_synced:"Hub-тэй синк хийгдсэн"};

export default function MembershipExitModule(){
 const [token,setToken]=useState(""); const [reason,setReason]=useState(""); const [items,setItems]=useState<ExitRequest[]>([]);
 const [busy,setBusy]=useState(false); const [error,setError]=useState(""); const [message,setMessage]=useState("");
 async function load(){
  if(!API||!token.trim()){setError("API хаяг болон эрхийн токен шаардлагатай.");return}
  setBusy(true);setError("");setMessage("");
  try{const r=await fetch(API+"/membership-exit-requests/me",{headers:{Authorization:"Bearer "+token.trim()}});
   if(!r.ok)throw new Error("Хүсэлт татах боломжгүй ("+r.status+")");
   setItems(await r.json());setMessage("Хүсэлтийн түүх шинэчлэгдлээ.");
  }catch(e){setError(e instanceof Error?e.message:"Серверийн алдаа")}finally{setBusy(false)}
 }
 async function submit(){
  if(reason.trim().length<3){setError("Шалтгаанаа 3-аас дээш тэмдэгтээр бичнэ үү.");return}
  if(!API||!token.trim()){setError("API хаяг болон эрхийн токен шаардлагатай.");return}
  setBusy(true);setError("");setMessage("");
  try{const r=await fetch(API+"/membership-exit-requests",{method:"POST",headers:{Authorization:"Bearer "+token.trim(),"Content-Type":"application/json"},body:JSON.stringify({reason:reason.trim()})});
   if(!r.ok)throw new Error(r.status===409?"Танд хүлээгдэж буй хүсэлт байна.":"Хүсэлт илгээж чадсангүй ("+r.status+")");
   setReason("");setMessage("Хүсэлтийг бүртгэлээ. Эцсийн гишүүнчлэлийн төлөв Hub дээр эрх бүхий журмаар шинэчлэгдэнэ.");await load();
  }catch(e){setError(e instanceof Error?e.message:"Илгээхэд алдаа гарлаа")}finally{setBusy(false)}
 }
 return <section className="engagement-view">
  <div className="engagement-heading"><div><div className="eyebrow">MEMBERSHIP LIFECYCLE</div><h1>Гишүүнчлэлээс гарах хүсэлт</h1><p>Өөрийн хүсэлтийг илгээж, шийдвэрлэлтийн явцыг хянах.</p></div></div>
  <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Гишүүнчлэлийн бүртгэлийн хамгаалалт</strong><p>Энэ хүсэлт нь зөвхөн хүсэлт бүртгэнэ. Хорооны эрх бүхий шийдвэр болон OT Union Hub-ийн баталгаажуулалтгүйгээр гишүүнчлэлийн төлөв өөрчлөгдөхгүй.</p></div></div>
  <div className="engagement-connect"><label>API эрхийн токен<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Нэвтрэлтийн үйлчилгээний токен"/></label><button className="secondary-button" disabled={busy||!token.trim()} onClick={load}><RefreshCw size={15}/>Хүсэлтийн түүх</button></div>
  <div className="add-member-form"><h2>Шинэ хүсэлт гаргах</h2><label>Хүсэлтийн шалтгаан<textarea rows={4} maxLength={1000} value={reason} onChange={e=>setReason(e.target.value)} placeholder="Хүсэлтийн үндэслэлээ бичнэ үү."/></label><div className="form-actions"><button className="primary-button" disabled={busy||!token.trim()||reason.trim().length<3} onClick={submit}>{busy?"Илгээж байна":"Хүсэлт илгээх"}</button></div></div>
  {error&&<div className="engagement-error"><AlertCircle size={17}/>{error}</div>}{message&&<div className="engagement-success"><CheckCircle2 size={17}/>{message}</div>}
  <div className="engagement-list-head"><div><h2>Миний хүсэлтүүд</h2><p>Хүсэлт бүрийн төлөв болон шийдвэрийн тайлбар</p></div></div>
  {items.length===0?<p className="engagement-empty">Түүхийг татахад хүсэлтүүд энд харагдана.</p>:items.map(item=><article className="review-item" key={item.id}><strong>{statusLabel[item.status]||item.status}</strong><p>{item.reason}</p><small><Clock3 size={13}/> {new Date(item.created_at).toLocaleString("mn-MN")}</small>{item.review_note&&<p>Шийдвэрийн тайлбар: {item.review_note}</p>}</article>)}
 </section>
}
