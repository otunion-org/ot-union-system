import { useCallback, useMemo, useState, type FormEvent } from "react";
import DocumentPreview from "./DocumentPreview";
import { FilePlus2, Search, Filter, CalendarClock, FileText, X, CheckCircle2 } from "lucide-react";

type Direction = "Ирсэн" | "Явсан" | "Дотоод";
type Status = "Бүртгэсэн" | "Хариу хүлээж байна" | "Шийдвэрлэж байна" | "Хаасан";
type DocumentRow = {
  id: number; regNo: string; direction: Direction; subject: string; sender: string;
  receivedAt: string; dueDate: string; owner: string; status: Status;
};

const initialRows: DocumentRow[] = [
  { id: 1, regNo: "ИР-2026-001", direction: "Ирсэн", subject: "Хамтын гэрээний хэрэгжилтийн мэдээлэл ирүүлэх тухай", sender: "Оюу Толгой ХХК", receivedAt: "2026-12-18", dueDate: "2026-12-28", owner: "Нарийн бичгийн дарга", status: "Хариу хүлээж байна" },
  { id: 2, regNo: "ЯВ-2026-001", direction: "Явсан", subject: "Ажлын хэсгийн уулзалт товлох тухай", sender: "Хүний нөөцийн газар", receivedAt: "2026-12-16", dueDate: "2026-12-23", owner: "Хорооны дарга", status: "Шийдвэрлэж байна" },
  { id: 3, regNo: "ДОТ-2026-001", direction: "Дотоод", subject: "2027 оны ажлын төлөвлөгөө боловсруулах", sender: "Хорооны ажлын алба", receivedAt: "2026-12-12", dueDate: "2026-12-30", owner: "Ажлын алба", status: "Бүртгэсэн" },
];

export default function DocumentsModule() {
  const [rows, setRows] = useState<DocumentRow[]>(initialRows);
  const [showForm, setShowForm] = useState(false);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("Бүгд");
  const [direction, setDirection] = useState<Direction>("Ирсэн");
  const [subject, setSubject] = useState("");
  const [sender, setSender] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [owner, setOwner] = useState("");
  const [notice, setNotice] = useState("");
  const [previewFile, setPreviewFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState("");
  const closePreview = useCallback(() => setPreviewFile(null), []);

  function selectPreviewFile(file?: File) {
    setFileError("");
    if (!file) return;
    if (!["application/pdf", "image/png", "image/jpeg"].includes(file.type)) {
      setFileError("Зөвхөн PDF, PNG, JPG файлыг шууд үзнэ. Бусад төрлийг татаж авч тусдаа нээнэ үү.");
      return;
    }
    if (file.size > 25 * 1024 * 1024) {
      setFileError("Шууд үзэх файлын хэмжээ 25 MB-аас ихгүй байна.");
      return;
    }
    setPreviewFile(file);
  }

  const visible = useMemo(() => rows.filter((row) => {
    const matchesQuery = [row.regNo, row.subject, row.sender, row.owner].join(" ").toLowerCase().includes(query.toLowerCase());
    return matchesQuery && (filter === "Бүгд" || row.status === filter);
  }), [rows, query, filter]);

  const counts = {
    total: rows.length,
    waiting: rows.filter((r) => r.status === "Хариу хүлээж байна").length,
    active: rows.filter((r) => r.status === "Шийдвэрлэж байна").length,
    closed: rows.filter((r) => r.status === "Хаасан").length,
  };

  function registerDocument(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const year = new Date().getFullYear();
    const prefix = direction === "Ирсэн" ? "ИР" : direction === "Явсан" ? "ЯВ" : "ДОТ";
    const nextNumber = rows.filter((r) => r.direction === direction).length + 1;
    const row: DocumentRow = {
      id: Math.max(0, ...rows.map((r) => r.id)) + 1,
      regNo: `${prefix}-${year}-${String(nextNumber).padStart(3, "0")}`,
      direction, subject: subject.trim(), sender: sender.trim(),
      receivedAt: new Date().toISOString().slice(0, 10), dueDate,
      owner: owner.trim(), status: "Бүртгэсэн",
    };
    setRows((current) => [row, ...current]);
    setSubject(""); setSender(""); setDueDate(""); setOwner("");
    setShowForm(false);
    setNotice("Баримтыг туршилтын жагсаалтад нэмлээ. Энэ бүртгэл серверт хадгалагдаагүй.");
  }

  function updateStatus(id: number, status: Status) {
    setRows((current) => current.map((r) => r.id === id ? { ...r, status } : r));
  }

  return <section className="documents-view">
    <div className="documents-heading">
      <div><div className="eyebrow">DOCUMENT CONTROL</div><h1>Бичиг баримтын удирдлага</h1><p>Ирсэн, явсан болон дотоод баримтын бүртгэл, хариуцах эзэн, хугацаа, шийдвэрлэлтийг хянана.</p></div>
      <button className="primary-button" onClick={() => { setShowForm(!showForm); setNotice(""); }}><FilePlus2 size={16}/>{showForm ? "Форм хаах" : "Шинэ бичиг бүртгэх"}</button>
    </div>
    <div className="demo-warning"><FileText size={17}/><span><strong>Туршилтын өгөгдөл.</strong> Энэ дэлгэцийн жишээ бүртгэл болон таны нэмэх бичиг зөвхөн тухайн нээлттэй хуудасны санах ойд байна. Серверт хадгалах, албан ёсны дугаар олгох, файл хавсаргах боломж хараахан холбогдоогүй.</span></div>
    {notice && <div className="document-success"><CheckCircle2 size={16}/>{notice}</div>}
    {showForm && <form className="document-form" onSubmit={registerDocument}>
      <h2>Шинэ баримтын бүртгэл</h2>
      <div className="document-fields">
        <label>Баримтын төрөл<select value={direction} onChange={(e) => setDirection(e.target.value as Direction)}><option>Ирсэн</option><option>Явсан</option><option>Дотоод</option></select></label>
        <label>Илгээгч / Хүлээн авагч<input required value={sender} onChange={(e) => setSender(e.target.value)} placeholder="Байгууллага, нэгж"/></label>
        <label className="wide">Гарчиг / Товч утга<input required value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Баримтын агуулгыг товч бичнэ үү"/></label>
        <label>Хариуцах ажилтан<input required value={owner} onChange={(e) => setOwner(e.target.value)} placeholder="Албан тушаал / ажилтан"/></label>
        <label>Хариу өгөх хугацаа<input type="date" required value={dueDate} onChange={(e) => setDueDate(e.target.value)}/></label>
      </div>
      <div className="document-form-actions"><button type="button" className="secondary-button" onClick={() => setShowForm(false)}><X size={15}/> Болих</button><button type="submit" className="primary-button">Туршилтаар бүртгэх</button></div>
    </form>}
    <div className="document-stats">
      <div><span>Нийт баримт</span><strong>{counts.total}</strong></div>
      <div><span>Хариу хүлээж байна</span><strong>{counts.waiting}</strong></div>
      <div><span>Шийдвэрлэж байна</span><strong>{counts.active}</strong></div>
      <div><span>Хаасан</span><strong>{counts.closed}</strong></div>
    </div>
    <div className="document-tools">
      <div className="document-search"><Search size={16}/><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Дугаар, гарчиг, байгууллага, ажилтнаар хайх"/></div>
      <label className="document-filter"><Filter size={15}/><select value={filter} onChange={(e) => setFilter(e.target.value)}><option>Бүгд</option><option>Бүртгэсэн</option><option>Хариу хүлээж байна</option><option>Шийдвэрлэж байна</option><option>Хаасан</option></select></label>
    </div>
    <div className="document-preview-tools"><label className="secondary-button document-pick-file"><FileText size={15}/> Төхөөрөмжөөс PDF / зураг сонгох<input type="file" accept="application/pdf,image/png,image/jpeg,.pdf,.png,.jpg,.jpeg" onChange={(event) => { selectPreviewFile(event.target.files?.[0]); event.currentTarget.value = ""; }}/></label><span>Сонгосон файлыг татахгүйгээр энэ дэлгэцэд нээнэ.</span></div>
    {fileError && <div className="document-preview-error" role="alert">{fileError}</div>}
    <div className="document-table-wrap"><table className="document-table"><thead><tr><th>Бүртгэлийн дугаар</th><th>Баримтын мэдээлэл</th><th>Огноо / хугацаа</th><th>Хариуцах эзэн</th><th>Төлөв</th></tr></thead><tbody>
      {visible.map((row) => <tr key={row.id}><td><strong>{row.regNo}</strong><small>{row.direction}</small></td><td><strong>{row.subject}</strong><small>{row.sender}</small></td><td><span>{row.receivedAt}</span><small><CalendarClock size={12}/> Дуусах: {row.dueDate || "Тодорхойгүй"}</small></td><td>{row.owner || "—"}</td><td><select className={`doc-status ${row.status === "Хаасан" ? "closed" : row.status === "Хариу хүлээж байна" ? "waiting" : ""}`} value={row.status} onChange={(e) => updateStatus(row.id, e.target.value as Status)}><option>Бүртгэсэн</option><option>Хариу хүлээж байна</option><option>Шийдвэрлэж байна</option><option>Хаасан</option></select></td></tr>)}
      {visible.length === 0 && <tr><td colSpan={5} className="document-empty">Тохирох баримт олдсонгүй.</td></tr>}
    </tbody></table></div>
    {previewFile && <DocumentPreview file={previewFile} onClose={closePreview}/>}
    <p className="module-footnote">Энэ эхний үзүүлэгч нь төхөөрөмжөөс сонгосон PDF / PNG / JPG файлыг л шууд харуулна. Байгууллагын серверт хадгалсан баримтыг эрхийн дагуу үзэх, хувилбарын түүхтэй холбох нь дараагийн API болон нэвтрэлтийн интеграцийн ажил.</p>
  </section>;
}
