import { useMemo, useState } from "react";
import { FileSignature, Search, ShieldCheck, Clock3, AlertCircle, RefreshCw } from "lucide-react";

type SignatureRequest = {id:string;document_id:string;document_version_id:string;document_sha256:string;workflow_mode:"sequential"|"parallel";status:string;created_by_subject:string;created_at:string;expires_at:string|null;cancelled_at:string|null};
const API=(import.meta.env.VITE_API_BASE_URL||"").replace(/\/$/,"");
const statusNames:Record<string,string>={pending:"Гарын үсэг хүлээж байна",partially_signed:"Хэсэгчлэн баталгаажсан",signed:"Гарын үсэг зурсан",declined:"Татгалзсан",cancelled:"Цуцалсан",expired:"Хугацаа дууссан"};

export default function SignatureModule(){
 const [rows,setRows]=useState<SignatureRequest[]>([]),[query,setQuery]=useState(""),[token,setToken]=useState(""),[loading,setLoading]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState("");
 async function load(){
  setLoading(true);setError("");setNotice("");
  try{
   if(!API)throw new Error("VITE_API_BASE_URL тохируулаагүй байна.");
   if(!token.trim())throw new Error("Эрх бүхий access token оруулна уу.");
   const response=await fetch(API+"/signature-requests",{headers:{Authorization:"Bearer "+token.trim()}});
   if(!response.ok){let message="Гарын үсгийн хүсэлт татахад алдаа гарлаа ("+response.status+")";try{const data=await response.json();message=data.detail||message;}catch{}throw new Error(message);}
   const data=await response.json();if(!Array.isArray(data))throw new Error("Серверийн хариуны формат буруу байна.");
   setRows(data);setNotice("Гарын үсгийн хүсэлтийн бодит бүртгэлийг серверээс татлаа.");
  }catch(e){setError(e instanceof Error?e.message:"Тодорхойгүй алдаа.");}finally{setLoading(false);}
 }
 const visible=useMemo(()=>rows.filter(x=>(x.id+" "+x.document_id+" "+x.status+" "+x.created_by_subject).toLowerCase().includes(query.toLowerCase())),[rows,query]);
 const pending=rows.filter(x=>x.status==="pending"||x.status==="partially_signed").length;
 return <section className="workspace-view">
  <div className="workspace-heading"><div><div className="eyebrow">TRUSTED ELECTRONIC SIGNATURE</div><h1>Цахим гарын үсэг, баталгаажуулалт</h1><p>Баримтын хувилбар, гарын үсэг зурах дараалал, баталгаажуулалтын хүсэлтийг серверийн бүртгэлээр хянана.</p></div><span className="module-icon"><FileSignature size={22}/></span></div>
  <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Хуульд нийцсэн гарын үсгийн зарчим</strong><p>Зураг, зурсан гарын үсэг, нэр бичих нь дангаараа хуульд нийцсэн цахим гарын үсэг болохгүй. Бодит гарын үсгийг эрх бүхий үйлчилгээ үзүүлэгчээр баталгаажуулах шаардлагатай.</p></div></div>
  <div className="analytics-warning"><AlertCircle size={18}/><span>Үйлчилгээ үзүүлэгч холбогдоогүй байна. Энэ систем одоогоор хууль зүйн хүчинтэй гарын үсэг үүсгэхгүй. PIN, OTP, нууц түлхүүрийг энэ дэлгэцэд бүү оруул.</span></div>
  <div className="document-form"><h2>Аюулгүй API холболт</h2><div className="document-fields"><label className="wide">Удирдлагын access token<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Access token"/></label></div><div className="document-form-actions"><button className="secondary-button" onClick={()=>void load()} disabled={loading||!token.trim()}><RefreshCw size={15}/>{loading?"Татаж байна":"Хүсэлтүүд татах"}</button></div>{error&&<div className="analytics-warning" role="alert">{error}</div>}{notice&&<div className="document-success">{notice}</div>}</div>
  <div className="document-stats"><div><span>Серверт бүртгэлтэй</span><strong>{rows.length}</strong></div><div><span>Хүлээгдэж буй</span><strong>{pending}</strong></div><div><span>Дууссан</span><strong>{rows.filter(x=>x.status==="signed").length}</strong></div><div><span>Цуцалсан / хугацаа дууссан</span><strong>{rows.filter(x=>x.status==="cancelled"||x.status==="expired").length}</strong></div></div>
  <div className="document-tools"><div className="document-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Баримт, хүсэлтийн ID, төлөвөөр хайх"/></div></div>
  <div className="review-list">{visible.map(x=><article className="review-item" key={x.id}><div className="review-item-head"><strong><FileSignature size={16}/> Баримт: {x.document_id}</strong><span>{statusNames[x.status]||x.status}</span></div><p>Хүсэлтийн ID: {x.id}</p><small><Clock3 size={13}/> {new Date(x.created_at).toLocaleString("mn-MN")} · {x.workflow_mode==="sequential"?"Дараалсан":"Зэрэгцээ"} гарын үсэг</small><p>Хувилбарын ID: {x.document_version_id}</p>{x.expires_at&&<small>Дуусах хугацаа: {new Date(x.expires_at).toLocaleString("mn-MN")}</small>}</article>)}{rows.length===0&&<div className="review-item">Серверээс бүртгэл татсаны дараа хүсэлтүүд энд харагдана. Одоогоор зохиомол хүсэлт харуулахгүй.</div>}{rows.length>0&&visible.length===0&&<div className="review-item">Хайлтад тохирох хүсэлт олдсонгүй.</div>}</div>
  <div className="analytics-source"><strong>Дараагийн зайлшгүй холболтууд</strong><span>1. Монгол Улсад эрх бүхий цахим гарын үсгийн үйлчилгээ үзүүлэгчийг сонгож гэрээ, API нөхцөлийг баталгаажуулах</span><span>2. Баримтын эцсийн хувилбарын SHA-256 hash болон timestamp-ийг үйлчилгээ үзүүлэгчтэй холбох</span><span>3. Сертификат, баталгаажуулалтын үр дүн, хүчингүй болсон эсэхийг шалгах боломжтой болгох</span><span>4. Хувь хүний гарын үсэг болон байгууллагын цахим тамгыг тусад нь удирдах</span></div>
 </section>;
}
