import { useMemo, useState } from "react";
import {
  Activity, BookOpen, CalendarDays, ChevronRight, CircleHelp,
  FileText, Handshake, Home, Landmark, Menu, Search, ShieldCheck,
  Users, Wallet, X, UserPlus, Filter, QrCode
} from "lucide-react";

type Section = "home" | "members" | "circles" | "agreement" | "finance" | "law" | "ai" | "events";
type MemberStatus = "Идэвхтэй" | "Түр түдгэлзсэн";
type Member = { id: string; name: string; circle: string; status: MemberStatus };

const navItems: { id: Section; label: string; icon: typeof Home }[] = [
  { id: "home", label: "Нүүр хуудас", icon: Home },
  { id: "members", label: "Гишүүд", icon: Users },
  { id: "circles", label: "9 тойрог", icon: Handshake },
  { id: "agreement", label: "Хамтын гэрээ", icon: FileText },
  { id: "finance", label: "Санхүү", icon: Wallet },
  { id: "law", label: "Хууль, эрх зүй", icon: Landmark },
  { id: "ai", label: "AI туслахууд", icon: Activity },
  { id: "events", label: "Хурал, үйл ажиллагаа", icon: CalendarDays },
];

const cards = [
  { label: "Гишүүдийн бүртгэл", description: "Гишүүний мэдээлэл, үнэмлэх, QR код", icon: Users, section: "members" as Section },
  { label: "Тойргийн удирдлага", description: "9 тойргийн бүтэц, төлөөлөл, тайлан", icon: Handshake, section: "circles" as Section },
  { label: "Хамтын гэрээ", description: "Заалтын хэрэгжилт, хяналт, санал хүсэлт", icon: FileText, section: "agreement" as Section },
  { label: "Санхүү, тайлан", description: "Орлого, зарлага, төсөв, аудитын мөр", icon: Wallet, section: "finance" as Section },
  { label: "Хууль, эрх зүй", description: "Монгол болон олон улсын хөдөлмөрийн эрх зүй", icon: Landmark, section: "law" as Section },
  { label: "AI мэргэжилтнүүд", description: "Хууль, систем, удирдлага, нийцлийн туслах", icon: Activity, section: "ai" as Section },
];

const demoMembers: Member[] = [
  { id: "DEMO-001", name: "Бат-Эрдэнэ (жишээ)", circle: "1-р тойрог", status: "Идэвхтэй" },
  { id: "DEMO-002", name: "Саруул (жишээ)", circle: "2-р тойрог", status: "Идэвхтэй" },
  { id: "DEMO-003", name: "Тэмүүлэн (жишээ)", circle: "3-р тойрог", status: "Түр түдгэлзсэн" },
];

function App() {
  const [active, setActive] = useState<Section>("home");
  const [menuOpen, setMenuOpen] = useState(false);
  const [members, setMembers] = useState<Member[]>(demoMembers);
  const [query, setQuery] = useState("");
  const [circleFilter, setCircleFilter] = useState("Бүгд");
  const [statusFilter, setStatusFilter] = useState("Бүгд");
  const [showAdd, setShowAdd] = useState(false);
  const [newName, setNewName] = useState("");
  const [newCircle, setNewCircle] = useState("1-р тойрог");
  const [newStatus, setNewStatus] = useState<MemberStatus>("Идэвхтэй");
  const current = navItems.find((item) => item.id === active) ?? navItems[0];

  const navigate = (section: Section) => {
    setActive(section);
    setMenuOpen(false);
  };

  const filteredMembers = useMemo(() => members.filter((member) => {
    const matchesQuery = (member.name + " " + member.id).toLowerCase().includes(query.toLowerCase());
    const matchesCircle = circleFilter === "Бүгд" || member.circle === circleFilter;
    const matchesStatus = statusFilter === "Бүгд" || member.status === statusFilter;
    return matchesQuery && matchesCircle && matchesStatus;
  }), [members, query, circleFilter, statusFilter]);

  const addDemoMember = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!newName.trim()) return;
    const id = "DEMO-" + String(Date.now()).slice(-6);
    setMembers((existing) => [...existing, { id, name: newName.trim() + " (жишээ)", circle: newCircle, status: newStatus }]);
    setNewName("");
    setShowAdd(false);
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="icon-button mobile-menu" aria-label="Цэс нээх" onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <X size={21} /> : <Menu size={21} />}
        </button>
        <a className="brand" href="#" onClick={(event) => { event.preventDefault(); navigate("home"); }}>
          <span className="brand-mark">OT</span>
          <span><strong>OT UNION</strong><small>НЭГДСЭН ЦАХИМ СИСТЕМ</small></span>
        </a>
        <div className="topbar-right">
          <span className="environment"><span className="status-dot" /> Туршилтын хувилбар</span>
          <button className="login-button" disabled title="Нэвтрэх үйлчилгээ тохируулагдаагүй">Нэвтрэх</button>
        </div>
      </header>

      <div className="layout">
        <aside className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}>
          <div className="sidebar-label">ҮНДСЭН ЦЭС</div>
          <nav>
            {navItems.map(({ id, label, icon: Icon }) => (
              <button key={id} className={`nav-item ${active === id ? "active" : ""}`} onClick={() => navigate(id)}>
                <Icon size={18} /><span>{label}</span>{active === id && <ChevronRight size={16} className="nav-arrow" />}
              </button>
            ))}
          </nav>
          <div className="sidebar-note"><ShieldCheck size={18} /><span>Гишүүний мэдээлэл зөвхөн эрх бүхий хэрэглэгчид нээлттэй байна.</span></div>
        </aside>

        <main className="main-content">
          <div className="breadcrumb">OT UNION <span>/</span> {current.label}</div>
          {active === "home" ? (
            <>
              <section className="welcome"><div><div className="eyebrow">TOGETHER STRONGER</div><h1>Үйлдвэрчний эвлэлийн<br className="desktop-break" /> нэгдсэн удирдлагын систем</h1><p>Гишүүдийн эрх ашгийг хамгаалах, үйл ажиллагааг ил тод, шуурхай, нэгдсэн байдлаар удирдах цахим орчин.</p></div><div className="welcome-emblem"><ShieldCheck size={58} strokeWidth={1.2} /></div></section>
              <section className="notice"><div className="notice-icon"><CircleHelp size={20} /></div><div><strong>Хөгжүүлэлтийн туршилтын орчин</strong><p>Энэ хувилбарт бодит гишүүний мэдээлэл оруулахгүй. Нэвтрэх эрх, MFA болон өгөгдлийн хамгаалалтыг бүрэн тохируулсны дараа ашиглалтад шилжүүлнэ.</p></div></section>
              <div className="section-heading"><div><h2>Системийн үндсэн модулиуд</h2><p>Үйлдвэрчний эвлэлийн өдөр тутмын үйл ажиллагаа</p></div></div>
              <section className="module-grid">{cards.map(({ label, description, icon: Icon, section }) => <button className="module-card" key={section} onClick={() => navigate(section)}><span className="module-icon"><Icon size={21} /></span><span className="module-copy"><strong>{label}</strong><small>{description}</small></span><ChevronRight size={18} className="module-arrow" /></button>)}</section>
              <section className="bottom-grid"><div className="info-panel"><div className="panel-icon"><BookOpen size={19} /></div><div><strong>Эрх зүйд нийцсэн удирдлага</strong><p>Хууль, дүрэм, хамтын гэрээний хэрэгжилтийг баримтжуулж, хянана.</p></div></div><div className="info-panel"><div className="panel-icon"><ShieldCheck size={19} /></div><div><strong>Аюулгүй байдал нэн тэргүүнд</strong><p>Эрхийн хязгаарлалт, аудитын мөр, нууцлалын хамгаалалт.</p></div></div></section>
            </>
          ) : active === "members" ? (
            <section className="members-view">
              <div className="members-heading"><div><div className="eyebrow">MEMBERSHIP MANAGEMENT</div><h1>Гишүүдийн бүртгэл</h1><p>Жишээ өгөгдөл дээр хайлт, шүүлт, бүртгэлийн дэлгэцийг туршина.</p></div><button className="primary-button" onClick={() => setShowAdd(!showAdd)}><UserPlus size={17} /> Жишээ гишүүн нэмэх</button></div>
              <div className="demo-warning"><ShieldCheck size={18}/><span><strong>Зөвхөн туршилтын өгөгдөл.</strong> Энд бодит хүний нэр, утас, регистр, ажилтны дугаар бүү оруул. Нэмсэн мөрүүд зөвхөн энэ хөтчийн түр санах ойд байна.</span></div>
              <div className="member-stats"><div><span>Нийт жишээ</span><strong>{members.length}</strong></div><div><span>Идэвхтэй</span><strong>{members.filter(m => m.status === "Идэвхтэй").length}</strong></div><div><span>Түр түдгэлзсэн</span><strong>{members.filter(m => m.status === "Түр түдгэлзсэн").length}</strong></div></div>
              {showAdd && <form className="add-member-form" onSubmit={addDemoMember}><h2>Жишээ бүртгэл нэмэх</h2><label>Жишээ нэр<input value={newName} onChange={e => setNewName(e.target.value)} placeholder="Жишээ: Номин" required maxLength={60}/></label><div className="form-row"><label>Тойрог<select value={newCircle} onChange={e => setNewCircle(e.target.value)}>{Array.from({length:9},(_,i)=><option key={i}>{i+1}-р тойрог</option>)}</select></label><label>Төлөв<select value={newStatus} onChange={e => setNewStatus(e.target.value as MemberStatus)}><option>Идэвхтэй</option><option>Түр түдгэлзсэн</option></select></label></div><div className="form-actions"><button type="button" className="secondary-button" onClick={() => setShowAdd(false)}>Болих</button><button className="primary-button" type="submit">Түр нэмэх</button></div></form>}
              <div className="member-tools"><label className="search-box"><Search size={18}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Нэр эсвэл жишээ ID хайх"/></label><label className="filter-box"><Filter size={16}/><select value={circleFilter} onChange={e => setCircleFilter(e.target.value)}><option>Бүгд</option>{Array.from({length:9},(_,i)=><option key={i}>{i+1}-р тойрог</option>)}</select></label><label className="filter-box"><select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}><option>Бүгд</option><option>Идэвхтэй</option><option>Түр түдгэлзсэн</option></select></label></div>
              <div className="member-list"><div className="member-list-head"><span>ГИШҮҮНИЙ ЖИШЭЭ МЭДЭЭЛЭЛ</span><span>{filteredMembers.length} мөр</span></div>{filteredMembers.length ? filteredMembers.map(member => <div className="member-row" key={member.id}><div className="member-avatar"><Users size={19}/></div><div className="member-main"><strong>{member.name}</strong><small>{member.id} · {member.circle}</small></div><span className={`member-status ${member.status === "Идэвхтэй" ? "status-active" : "status-paused"}`}>{member.status}</span><span className="qr-placeholder" title="QR код дараагийн шатанд"><QrCode size={20}/></span></div>) : <div className="empty-state">Тохирох жишээ бүртгэл олдсонгүй.</div>}</div>
              <p className="module-footnote">QR үнэмлэх, импорт/экспорт, бодит бүртгэлийн сан болон эрхийн хяналтыг нэвтрэлт, хамгаалалтын суурь бүрэн болсны дараа холбоно.</p>
            </section>
          ) : (
            <section className="module-view"><div className="module-view-icon"><current.icon size={28} /></div><div className="eyebrow">OT UNION MODULE</div><h1>{current.label}</h1><p>Энэ модулийн дэлгэц, өгөгдлийн бүтэц болон эрхийн тохиргоог дараагийн хөгжүүлэлтийн үе шатанд холбоно.</p><div className="notice"><div className="notice-icon"><ShieldCheck size={20} /></div><div><strong>Хамгаалалтын тохиргоо хийгдэж байна</strong><p>Нэвтрэх үйлчилгээ бүрэн тохирохоос өмнө бодит гишүүний болон санхүүгийн мэдээлэл харуулахгүй.</p></div></div><button className="back-link" onClick={() => navigate("home")}>← Нүүр хуудас руу буцах</button></section>
          )}
          <footer><span>© 2026 OT UNION</span><span>TOGETHER STRONGER · Монгол / English</span></footer>
        </main>
      </div>
      {menuOpen && <button className="scrim" aria-label="Цэс хаах" onClick={() => setMenuOpen(false)} />}
    </div>
  );
}
export default App;
