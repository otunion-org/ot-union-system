import { useMemo, useState } from "react";
import { Plus, Search, CheckCircle2, Clock3, Circle, Download, Save, ShieldAlert } from "lucide-react";

type Props = { section: string; title: string };
type Item = { id: number; title: string; detail: string; owner: string; date: string; status: string };

const configs: Record<string, { intro: string; fields: string[]; seed: Item[] }> = {
  meetings: { intro: "Хурал, уулзалтын тов, хэлэлцэх асуудал, тэмдэглэл болон шийдвэрийн бүртгэл.", fields: ["Хурлын нэр", "Хэлэлцэх асуудал"], seed: [
    { id: 1, title: "Тэргүүлэгчдийн ээлжит хурал", detail: "Хорооны ажлын явц, шийдвэрийн хэрэгжилт", owner: "Нарийн бичгийн дарга", date: "2026-12-25", status: "Төлөвлөсөн" },
    { id: 2, title: "Тойргийн ахлагчдын уулзалт", detail: "Гишүүдийн санал, тулгамдсан асуудал", owner: "Зохион байгуулагч", date: "2026-12-28", status: "Ноорог" }
  ] },
  cooperation: { intro: "Хамтрагч байгууллага, албан харилцаа, уулзалт болон хамтарсан ажлын бүртгэл.", fields: ["Байгууллага / тал", "Хамтын ажиллагааны агуулга"], seed: [
    { id: 1, title: "Оюу Толгой ХХК", detail: "Хамтын гэрээний хэрэгжилтийн уулзалт", owner: "Хорооны дарга", date: "2026-12-30", status: "Хүлээгдэж буй" }
  ] },
  reports: { intro: "Сар, улирал, жилийн ажлын тайланг нэгтгэх, хянах, батлуулах.", fields: ["Тайлангийн нэр", "Гол үр дүн / тайлбар"], seed: [
    { id: 1, title: "2026 оны IV улирлын тайлан", detail: "Үйл ажиллагааны үр дүнг нэгтгэх", owner: "Нарийн бичгийн дарга", date: "2026-12-31", status: "Ноорог" }
  ] },
  plans: { intro: "Зорилт, хариуцах эзэн, хугацаа, явц болон биелэлтийн хяналт.", fields: ["Зорилт / ажил", "Хүлээгдэх үр дүн"], seed: [
    { id: 1, title: "Гишүүдийн санал авах", detail: "9 тойргоос санал нэгтгэх", owner: "Тойргийн ахлагчид", date: "2027-01-15", status: "Хийгдэж байна" },
    { id: 2, title: "Жилийн ажлын төлөвлөгөө", detail: "Тэргүүлэгчдээр хэлэлцүүлж батлуулах", owner: "Хорооны дарга", date: "2027-01-10", status: "Төлөвлөсөн" }
  ] },
  agreement: { intro: "2025–2027 оны хамтын гэрээний заалт, хариуцах тал, нотлох баримт, хэрэгжилтийн хяналт.", fields: ["Заалтын нэр / дугаар", "Хэрэгжилтийн нотолгоо / тайлбар"], seed: [
    { id: 1, title: "Хамтын гэрээний хэрэгжилтийн үнэлгээ", detail: "Заалт тус бүрээр нотлох баримт цуглуулах", owner: "Хорооны ажлын хэсэг", date: "2027-01-20", status: "Хийгдэж байна" },
    { id: 2, title: "Гишүүдийн санал, гомдол", detail: "Заалттай холбон бүртгэж шийдвэрлэлтийг хянах", owner: "Хариуцсан ажилтан", date: "2027-01-31", status: "Төлөвлөсөн" }
  ] },
  finance: { intro: "Орлого, зарлага, төсөв, баримтын бүрдэл болон аудитын мөр. Энэ туршилтын өгөгдөл бодит санхүүгийн гүйлгээ биш.", fields: ["Гүйлгээ / төсвийн мөр", "Дүн ба зориулалтын тайлбар"], seed: [
    { id: 1, title: "Гишүүний татварын орлого", detail: "Жишээ бичлэг — бодит дүн биш", owner: "Санхүү", date: "2026-12-22", status: "Хянах шаардлагатай" },
    { id: 2, title: "Үйл ажиллагааны зардал", detail: "Жишээ бичлэг — баримт хавсаргаагүй", owner: "Санхүү", date: "2026-12-22", status: "Ноорог" }
  ] },
  law: { intro: "Монгол Улсын хууль, олон улсын конвенц, дүрэм журам, гэрээний судалгаа ба эрх зүйн асуудлын бүртгэл.", fields: ["Эрх зүйн асуудал", "Асуулт / холбогдох баримт"], seed: [
    { id: 1, title: "Хөдөлмөрийн тухай хууль", detail: "Хамаарах зүйл, заалтыг эх сурвалжаар нягтлах", owner: "Хуулийн ажлын хэсэг", date: "2027-01-05", status: "Судалж байна" },
    { id: 2, title: "Үйлдвэрчний эвлэлийн эрх зүйн орчин", detail: "Монгол Улсын хууль болон ОУХБ-ын конвенц", owner: "Хуулийн ажлын хэсэг", date: "2027-01-12", status: "Төлөвлөсөн" }
  ] },
  ai: { intro: "Хууль, систем, удирдлага, нийцлийн чиглэлийн AI туслахад өгөх ажлын хүсэлтийг энд бүртгэнэ. Энэ дэлгэц AI үйлчилгээтэй холбогдоогүй.", fields: ["Туслахад өгөх даалгавар", "Контекст / шаардлага"], seed: [
    { id: 1, title: "Хуулийн баримт бичиг нягтлах", detail: "Эх сурвалж, хүчин төгөлдөр огноо, зүйл заалтыг шалгах", owner: "Хуулийн туслах", date: "2027-01-05", status: "Бэлтгэх" },
    { id: 2, title: "Хорооны ажлын тайлан боловсруулах", detail: "Үзүүлэлт, үр дүн, нотлох баримтад тулгуурлах", owner: "Удирдлагын туслах", date: "2027-01-10", status: "Бэлтгэх" }
  ] },
  "members": { intro: "OT Union Hub-ээс ирсэн гишүүний мэдээллийг зөвхөн унших горимоор харах. Эх бүртгэлийг энэ системд өөрчлөхгүй.", fields: ["Гишүүний лавлах", "Эрхийн дагуу харах мэдээлэл"], seed: [] },
  "circles": { intro: "15 тойргийн бүтэц, ахлагчийн эрх, үйл ажиллагааны нэгтгэл. Харьяаллын эх мэдээллийг Hub удирдана.", fields: ["Тойргийн нэр", "Тайлбар / хариуцагч"], seed: [] },
  "cases": { intro: "Гишүүдийн өргөдөл, гомдлын нууцлалтай бүртгэл ба шийдвэрлэлтийн явц.", fields: ["Хүсэлтийн гарчиг", "Асуудлын тайлбар"], seed: [] },
  "information-requests": { intro: "Хамтын хэлэлцээний хүрээнд мэдээлэл хүсэх, хариу болон хугацааны бүртгэл.", fields: ["Мэдээлэл хүсэлтийн нэр", "Хүсэлт / холбогдох баримт"], seed: [] },
  "digital-id": { intro: "OT Union Hub-аас ирсэн цахим үнэмлэх, QR болон гэрчилгээний төлөвийг харах.", fields: ["Үнэмлэхийн лавлагаа", "Баталгаажуулалтын тайлбар"], seed: [] },
  "surveys": { intro: "Гишүүдийн санал асуулгын агуулга, оролцоо, үр дүнгийн нэгтгэл.", fields: ["Санал асуулгын нэр", "Асуулга / тайлбар"], seed: [] },
  "communications": { intro: "evlel.mn редакц болон OT UNION-ийн мэдээллийн сувгийн нийтлэл, редакцын календарь.", fields: ["Контентын гарчиг", "Агуулга / редакцын тэмдэглэл"], seed: [] },
  "hr": { intro: "Хорооны ажилтны үүрэг, ажлын гүйцэтгэл, үнэлгээ болон сургалтын бүртгэл.", fields: ["Ажил / үүргийн нэр", "Гүйцэтгэлийн тайлбар"], seed: [] },
  "integration": { intro: "OT Union Hub эх апптай сервер хоорондын зөвхөн унших API интеграцын төлөв, синхрончлолын хяналт. Бодит sync идэвхтэй гэж үзэхгүй.", fields: ["Интеграцын үйл явдал", "Төлөв / техникийн тэмдэглэл"], seed: [] },
  "command": { intro: "Хорооны ажлын явц, хугацаа, хариуцагч, эрсдэлийн нэгдсэн хяналт.", fields: ["Хяналтын ажил", "Явц / эрсдэлийн тайлбар"], seed: [] },
  "compliance": { intro: "Хамтын гэрээний 84 заалтын хэрэгжилт, нотлох баримт, хугацааны хяналт.", fields: ["Заалтын дугаар / нэр", "Хэрэгжилтийн нотолгоо"], seed: [] },
  "disputes": { intro: "Хэрэг тус бүрийн материал, шүүхийн тов, шийдвэрлэлтийн түүх.", fields: ["Хэргийн нэр / дугаар", "Материал / явцын тэмдэглэл"], seed: [] },
  "tasks": { intro: "Хурлын шийдвэрээс даалгавар үүсгэж, хариуцагч болон биелэлтийг хянах.", fields: ["Даалгаврын нэр", "Шийдвэр / хүлээгдэх үр дүн"], seed: [] },
  "insights": { intro: "Гишүүдийн санал хүсэлтийг сэдэв, давтамж, асуудлаар нэгтгэн шинжлэх.", fields: ["Шинжилгээний сэдэв", "Эх сурвалж / тайлбар"], seed: [] },
  "performance": { intro: "Хорооны ажилтны ажлын төлөвлөгөө, KPI болон гүйцэтгэлийн үнэлгээ.", fields: ["Үнэлгээний нэр", "Үзүүлэлт / нотолгоо"], seed: [] },
  "knowledge": { intro: "Баталгаатай баримт бичгээс эх сурвалжтай хайлт хийх OT UNION AI мэдлэгийн сан.", fields: ["Мэдлэгийн сангийн нэр", "Эх сурвалж / тайлбар"], seed: [] },
  "circlepulse": { intro: "15 тойргийн идэвх, санал, хурал, асуудлын тайлангийн нэгтгэл.", fields: ["Тойргийн тайлан", "Үзүүлэлт / тайлбар"], seed: [] },
};

export default function WorkspaceModule({ section, title }: Props) {
  const config = configs[section] ?? configs.plans;
  const [items, setItems] = useState<Item[]>(config.seed);
  const [query, setQuery] = useState("");
  const [first, setFirst] = useState("");
  const [second, setSecond] = useState("");
  const [owner, setOwner] = useState("");
  const [date, setDate] = useState("2027-01-15");
  const [showForm, setShowForm] = useState(false);
  const [notice, setNotice] = useState("");
  const filtered = useMemo(() => items.filter(x => (x.title + " " + x.detail + " " + x.owner).toLowerCase().includes(query.toLowerCase())), [items, query]);
  const add = () => {
    if (!first.trim()) { setNotice("Нэр / гарчгаа оруулна уу."); return; }
    setItems(prev => [{ id: Math.max(0, ...prev.map(x => x.id)) + 1, title: first.trim(), detail: second.trim() || "Тайлбар оруулаагүй", owner: owner.trim() || "Тодорхойлоогүй", date, status: "Ноорог" }, ...prev]);
    setFirst(""); setSecond(""); setOwner(""); setShowForm(false); setNotice("Туршилтын бүртгэл нэмэгдлээ. Серверт хадгалагдаагүй.");
  };
  const cycle = (id: number) => setItems(prev => prev.map(x => x.id === id ? { ...x, status: x.status === "Ноорог" ? "Хийгдэж байна" : x.status === "Хийгдэж байна" ? "Дууссан" : "Ноорог" } : x));
  const exportCsv = () => {
    const csv = ["Гарчиг,Тайлбар,Хариуцагч,Хугацаа,Төлөв", ...filtered.map(x => [x.title,x.detail,x.owner,x.date,x.status].map(v => '"' + v.replace(/"/g, '""') + '"').join(","))].join("\n");
    const url = URL.createObjectURL(new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a"); a.href = url; a.download = "ot-union-" + section + "-demo.csv"; a.click(); URL.revokeObjectURL(url);
  };
  return <section className="module-view">
    <div className="eyebrow">OT UNION · ТУРШИЛТЫН МОДУЛЬ</div><h1>{title}</h1><p>{config.intro}</p>
    <div className="notice"><div className="notice-icon"><ShieldAlert size={20}/></div><div><strong>Туршилтын өгөгдөл</strong><p>Энд нэмсэн болон өөрчилсөн мэдээлэл зөвхөн энэ хөтчийн нээлттэй хугацаанд хадгалагдана. Бодит бүртгэл, санхүүгийн гүйлгээ, хууль зүйн дүгнэлт үүсгэхгүй.</p></div></div>
    <div className="section-heading"><div><h2>Бүртгэл ({filtered.length})</h2><p>Жагсаалт, хайлт, төлөвийн туршилт</p></div><button className="login-button" onClick={() => setShowForm(v => !v)}><Plus size={16}/> Нэмэх</button></div>
    {showForm && <div className="info-panel" style={{display:"grid",gap:12,marginBottom:16}}>
      <label>{config.fields[0]}<input value={first} onChange={e=>setFirst(e.target.value)} placeholder="Нэр / гарчиг"/></label>
      <label>{config.fields[1]}<textarea value={second} onChange={e=>setSecond(e.target.value)} placeholder="Тайлбар..." rows={3}/></label>
      <label>Хариуцах эзэн<input value={owner} onChange={e=>setOwner(e.target.value)} placeholder="Албан тушаал / нэгж"/></label>
      <label>Хугацаа<input type="date" value={date} onChange={e=>setDate(e.target.value)}/></label>
      <div style={{display:"flex",gap:8,flexWrap:"wrap"}}><button className="login-button" onClick={add}><Save size={16}/> Хадгалах</button><button className="back-link" onClick={()=>setShowForm(false)}>Болих</button></div>
    </div>}
    <div style={{display:"flex",gap:8,alignItems:"center",margin:"12px 0",flexWrap:"wrap"}}><div style={{position:"relative",flex:"1 1 200px"}}><Search size={16} style={{position:"absolute",left:10,top:12}}/><input aria-label="Хайх" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Жагсаалтаас хайх..." style={{paddingLeft:34,width:"100%"}}/></div><button className="back-link" onClick={exportCsv}><Download size={16}/> CSV татах</button></div>
    {notice && <p role="status">{notice}</p>}
    <div style={{display:"grid",gap:10}}>{filtered.map(item=><article className="info-panel" key={item.id} style={{display:"grid",gap:8}}>
      <div style={{display:"flex",justifyContent:"space-between",gap:8,alignItems:"start"}}><strong>{item.title}</strong><span className="environment">{item.status}</span></div>
      <p>{item.detail}</p><small>Хариуцагч: {item.owner} · Хугацаа: {item.date}</small>
      <button className="back-link" onClick={()=>cycle(item.id)}>{item.status==="Дууссан" ? <CheckCircle2 size={16}/> : item.status==="Хийгдэж байна" ? <Clock3 size={16}/> : <Circle size={16}/>} Төлөв өөрчлөх</button>
    </article>)}</div>
    {filtered.length===0 && <p>Хайлтад тохирох бүртгэл олдсонгүй.</p>}
  </section>;
}
