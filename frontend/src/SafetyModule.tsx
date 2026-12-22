import { useMemo, useState, type FormEvent } from "react";
import { AlertTriangle, Plus, Search, ShieldCheck, Clock3 } from "lucide-react";

type Incident = { id:number; date:string; area:string; category:string; description:string; severity:string; status:string };
const seed:Incident[] = [
 {id:1,date:"2026-12-18",area:"Ил уурхай · авто зогсоол",category:"Хальтиргаа, мөстөлт",description:"Явган хүний замын мөсжилтийн эрсдэлийг мэдээлсэн.",severity:"Өндөр",status:"Арга хэмжээ хүлээгдэж байна"},
 {id:2,date:"2026-12-20",area:"Засварын талбай",category:"Тоног төхөөрөмж",description:"Хамгаалалтын бүсийн тэмдэглэгээг шалгах шаардлагатай.",severity:"Дунд",status:"Шалгаж байна"}
];
export default function SafetyModule(){
 const [rows,setRows]=useState<Incident[]>(seed);
 const [query,setQuery]=useState(""); const [show,setShow]=useState(false);
 const [date,setDate]=useState(new Date().toISOString().slice(0,10));
 const [area,setArea]=useState(""); const [category,setCategory]=useState("Хальтиргаа, мөстөлт");
 const [description,setDescription]=useState(""); const [severity,setSeverity]=useState("Дунд");
 const [notice,setNotice]=useState("");
 const visible=useMemo(()=>rows.filter(x=>(x.area+" "+x.category+" "+x.description).toLowerCase().includes(query.toLowerCase())),[rows,query]);
 function add(e:FormEvent){e.preventDefault();if(!area.trim()||!description.trim())return;
  setRows(p=>[{id:Math.max(0,...p.map(x=>x.id))+1,date,area:area.trim(),category,description:description.trim(),severity,status:"Шинээр бүртгэсэн"},...p]);
  setArea("");setDescription("");setShow(false);setNotice("Тохиолдлыг зөвхөн туршилтын жагсаалтад нэмлээ. Албан ёсны HSE мэдээллийн санд илгээгдээгүй.");
 }
 function advance(id:number){setRows(p=>p.map(x=>x.id===id?{...x,status:x.status==="Шинээр бүртгэсэн"?"Шалгаж байна":x.status==="Шалгаж байна"?"Арга хэмжээ хүлээгдэж байна":"Хаасан"}:x));}
 return <section className="workspace-view">
  <div className="workspace-heading"><div><div className="eyebrow">HEALTH · SAFETY · ENVIRONMENT</div><h1>ХАБЭА, эрсдэл ба ослын бүртгэл</h1><p>Аюул, осол, осолд дөхсөн тохиолдол болон залруулах арга хэмжээний туршилтын бүртгэл.</p></div><button className="primary-button" onClick={()=>{setShow(!show);setNotice("");}}><Plus size={16}/> {show?"Хаах":"Тохиолдол бүртгэх"}</button></div>
  <div className="notice"><div className="notice-icon"><ShieldCheck size={20}/></div><div><strong>Аюулгүй ажиллагааны чухал сануулга</strong><p>Энэ нь зөвхөн системийн демо. Бодит осол, гэмтэл, аюулыг компанийн батлагдсан шуурхай мэдээлэх сувгаар нэн даруй мэдээлнэ. Энэ дэлгэц нь яаралтай тусламжийн суваг биш.</p></div></div>
  <div className="analytics-warning"><AlertTriangle size={18}/><span>Туршилтын өгөгдөл. Энд оруулсан мэдээлэл серверт хадгалагдахгүй, ХАБЭА-н ажилтанд мэдэгдэл очихгүй.</span></div>
  {notice&&<div className="document-success">{notice}</div>}
  {show&&<form className="document-form" onSubmit={add}><h2>Аюул / тохиолдлын мэдээлэл</h2><div className="document-fields">
   <label>Огноо<input type="date" required value={date} onChange={e=>setDate(e.target.value)}/></label>
   <label>Байршил<input required value={area} onChange={e=>setArea(e.target.value)} placeholder="Талбай, хэсэг, байршил"/></label>
   <label>Ангилал<select value={category} onChange={e=>setCategory(e.target.value)}>{["Хальтиргаа, мөстөлт","Тээврийн хэрэгсэл","Тоног төхөөрөмж","Эргономик","Химийн бодис","Бусад"].map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Эрсдэлийн түвшин<select value={severity} onChange={e=>setSeverity(e.target.value)}><option>Бага</option><option>Дунд</option><option>Өндөр</option><option>Ноцтой</option></select></label>
   <label className="wide">Тайлбар<textarea required rows={4} value={description} onChange={e=>setDescription(e.target.value)} placeholder="Ажиглагдсан аюул, болсон үйл явдал, авах шаардлагатай арга хэмжээ"/></label>
  </div><div className="document-form-actions"><button type="submit" className="primary-button">Демо бүртгэх</button></div></form>}
  <div className="document-stats"><div><span>Нийт бүртгэл</span><strong>{rows.length}</strong></div><div><span>Өндөр эрсдэл</span><strong>{rows.filter(x=>x.severity==="Өндөр"||x.severity==="Ноцтой").length}</strong></div><div><span>Нээлттэй</span><strong>{rows.filter(x=>x.status!=="Хаасан").length}</strong></div><div><span>Хаасан</span><strong>{rows.filter(x=>x.status==="Хаасан").length}</strong></div></div>
  <div className="document-tools"><div className="document-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Байршил, ангилал, тайлбараар хайх"/></div></div>
  <div className="review-list">{visible.map(x=><article className="review-item" key={x.id}><div className="review-item-head"><strong>{x.category}</strong><span>{x.severity} эрсдэл</span></div><p>{x.description}</p><small><Clock3 size={13}/> {x.date} · {x.area}</small><div className="form-actions"><span>{x.status}</span><button className="secondary-button" onClick={()=>advance(x.id)} disabled={x.status==="Хаасан"}>Төлөв ахиулах</button></div></article>)}</div>
  <p className="module-footnote">Бодит ашиглалтад осол/аюулын ангилал, нууцлалын түвшин, мэдээлэгчийн хамгаалалт, зураг/баримтын хавсралт, баталгаажуулалт, хариуцагчийн даалгавар, хугацааны сануулга болон эрх бүхий ХАБЭА системийн API холболтыг нэмж шалгана.</p>
 </section>;
}
