import { useMemo, useState, type FormEvent } from "react";
import { FileSignature, Plus, Search, ShieldCheck, Clock3, AlertCircle } from "lucide-react";

type Request={id:number;title:string;signer:string;role:string;created:string;status:string;note:string};
const initial:Request[]=[
 {id:1,title:"2027 оны ажлын төлөвлөгөө",signer:"Хорооны дарга",role:"Баталгаажуулагч",created:"2026-12-20",status:"Гарын үсэг хүлээж байна",note:"Эцсийн хувилбарыг баталгаажуулах"},
 {id:2,title:"Тэргүүлэгчдийн хурлын тэмдэглэл №12",signer:"Нарийн бичгийн дарга",role:"Бэлтгэсэн",created:"2026-12-18",status:"Ноорог",note:"Хурлын тэмдэглэл"}
];
export default function SignatureModule(){
 const [rows,setRows]=useState(initial);const [query,setQuery]=useState("");const [show,setShow]=useState(false);
 const [title,setTitle]=useState("");const [signer,setSigner]=useState("");const [role,setRole]=useState("Баталгаажуулагч");const [note,setNote]=useState("");const [notice,setNotice]=useState("");
 const visible=useMemo(()=>rows.filter(x=>(x.title+" "+x.signer+" "+x.role).toLowerCase().includes(query.toLowerCase())),[rows,query]);
 function add(e:FormEvent){e.preventDefault();if(!title.trim()||!signer.trim())return;setRows(p=>[{id:Math.max(0,...p.map(x=>x.id))+1,title:title.trim(),signer:signer.trim(),role,created:new Date().toISOString().slice(0,10),status:"Ноорог",note:note.trim()},...p]);setTitle("");setSigner("");setNote("");setShow(false);setNotice("Гарын үсгийн хүсэлтийг демо жагсаалтад нэмлээ. Бодит гарын үсэг үүсээгүй.");}
 function advance(id:number){setRows(p=>p.map(x=>x.id===id?{...x,status:x.status==="Ноорог"?"Гарын үсэг хүлээж байна":x.status==="Гарын үсэг хүлээж байна"?"Баталгаажуулалт хүлээж байна":"Хаасан"}:x));}
 return <section className="workspace-view">
  <div className="workspace-heading"><div><div className="eyebrow">TRUSTED ELECTRONIC SIGNATURE</div><h1>Цахим гарын үсэг, баталгаажуулалт</h1><p>Баримтын хувилбар, гарын үсэг зурах дараалал, баталгаажуулалтын түүхийг хянах.</p></div><button className="primary-button" onClick={()=>{setShow(!show);setNotice("");}}><Plus size={16}/>{show?"Хаах":"Шинэ хүсэлт"}</button></div>
  <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Хуульд нийцсэн гарын үсгийн зарчим</strong><p>Энэ дэлгэц нь хүсэлтийн урсгалын демо. Зураг, зурсан гарын үсэг, нэр бичих нь дангаараа хуульд нийцсэн цахим гарын үсэг болохгүй. Бодит гарын үсгийг эрх бүхий үйлчилгээ үзүүлэгчээр баталгаажуулна.</p></div></div>
  <div className="analytics-warning"><AlertCircle size={18}/><span>Демо горим: үйлчилгээ үзүүлэгчтэй холбогдоогүй, баримтын hash, timestamp, сертификат болон аудитын нотолгоо үүсгэхгүй. Нууц түлхүүр, PIN, OTP энд оруулахгүй.</span></div>
  {notice&&<div className="document-success">{notice}</div>}
  {show&&<form className="document-form" onSubmit={add}><h2>Гарын үсгийн хүсэлт</h2><div className="document-fields">
   <label className="wide">Баримтын нэр<input required value={title} onChange={e=>setTitle(e.target.value)} placeholder="Жишээ: Хорооны хурлын тэмдэглэл"/></label>
   <label>Гарын үсэг зурах хүн<input required value={signer} onChange={e=>setSigner(e.target.value)} placeholder="Албан тушаал / нэр"/></label>
   <label>Үүрэг<select value={role} onChange={e=>setRole(e.target.value)}><option>Баталгаажуулагч</option><option>Хянагч</option><option>Гарын үсэг зурагч</option><option>Танилцагч</option></select></label>
   <label className="wide">Тайлбар<input value={note} onChange={e=>setNote(e.target.value)} placeholder="Нэмэлт тайлбар"/></label>
  </div><div className="document-form-actions"><button className="primary-button" type="submit">Демо хүсэлт үүсгэх</button></div></form>}
  <div className="document-stats"><div><span>Нийт хүсэлт</span><strong>{rows.length}</strong></div><div><span>Ноорог</span><strong>{rows.filter(x=>x.status==="Ноорог").length}</strong></div><div><span>Хүлээгдэж буй</span><strong>{rows.filter(x=>x.status.includes("хүлээж")||x.status.includes("хүлээгдэж")).length}</strong></div><div><span>Хаасан</span><strong>{rows.filter(x=>x.status==="Хаасан").length}</strong></div></div>
  <div className="document-tools"><div className="document-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Баримт, гарын үсэг зурагчаар хайх"/></div></div>
  <div className="review-list">{visible.map(x=><article className="review-item" key={x.id}><div className="review-item-head"><strong><FileSignature size={16}/> {x.title}</strong><span>{x.status}</span></div><p>{x.signer} · {x.role}</p><small><Clock3 size={13}/> {x.created}{x.note?" · "+x.note:""}</small><div className="form-actions"><button className="secondary-button" onClick={()=>advance(x.id)} disabled={x.status==="Хаасан"}>Демо төлөв өөрчлөх</button></div></article>)}</div>
  <div className="analytics-source"><strong>Бодит холболтын шаардлага</strong><span>1. Баримтын эцсийн хувилбарыг түгжиж SHA-256 hash үүсгэх</span><span>2. Эрх бүхий цахим гарын үсгийн үйлчилгээ үзүүлэгч рүү аюулгүй дамжуулах</span><span>3. Сертификат, timestamp, баталгаажуулалтын үр дүнг хадгалах</span><span>4. Хэн, хэзээ, ямар хувилбарт гарын үсэг зурсан аудитын мөр хадгалах</span><span>5. Байгууллагын цахим тамга болон хувь хүний гарын үсгийг тусад нь удирдах</span></div>
 </section>;
}
