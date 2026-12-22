import { useState } from "react";
import DocumentsModule from "./DocumentsModule";
import EngagementModule from "./EngagementModule";
import {
  Activity, BookOpen, CalendarDays, ChevronRight, CircleHelp,
  FileText, Handshake, Home, Landmark, Menu, ShieldCheck,
  Wallet, X
} from "lucide-react";

type Section = "home" | "documents" | "meetings" | "cooperation" | "reports" | "plans" | "agreement" | "finance" | "law" | "ai" | "engagement";

const navItems: { id: Section; label: string; icon: typeof Home }[] = [
  { id: "home", label: "Нүүр хуудас", icon: Home },
  { id: "documents", label: "Бичиг баримт", icon: FileText },
  { id: "meetings", label: "Хурал, уулзалт", icon: CalendarDays },
  { id: "cooperation", label: "Хамтын ажиллагаа", icon: Handshake },
  { id: "reports", label: "Ажлын тайлан", icon: Activity },
  { id: "plans", label: "Ажлын төлөвлөгөө", icon: BookOpen },
  { id: "agreement", label: "Хамтын гэрээ", icon: FileText },
  { id: "finance", label: "Санхүү", icon: Wallet },
  { id: "law", label: "Хууль, эрх зүй", icon: Landmark },
  { id: "ai", label: "AI туслахууд", icon: Activity },
  { id: "engagement", label: "Гишүүний идэвх", icon: Activity },
];

const cards = [
  { label: "Бичиг баримтын сан", description: "Ирсэн, явсан бичиг, шийдвэр, гэрээ", icon: FileText, section: "documents" as Section },
  { label: "Хурал, уулзалт", description: "Хуваарь, тэмдэглэл, шийдвэр, үүрэг", icon: CalendarDays, section: "meetings" as Section },
  { label: "Хамтын ажиллагаа", description: "Байгууллагын харилцаа, хамтарсан ажил", icon: Handshake, section: "cooperation" as Section },
  { label: "Ажлын тайлан", description: "Сар, улирал, жилийн тайлан", icon: Activity, section: "reports" as Section },
  { label: "Ажлын төлөвлөгөө", description: "Зорилт, эзэн, хугацаа, биелэлт", icon: BookOpen, section: "plans" as Section },
  { label: "Хамтын гэрээ", description: "Заалтын хэрэгжилт, хяналт, санал хүсэлт", icon: FileText, section: "agreement" as Section },
  { label: "Санхүү, тайлан", description: "Орлого, зарлага, төсөв, аудитын мөр", icon: Wallet, section: "finance" as Section },
  { label: "Хууль, эрх зүй", description: "Монгол болон олон улсын хөдөлмөрийн эрх зүй", icon: Landmark, section: "law" as Section },
  { label: "AI мэргэжилтнүүд", description: "Хууль, систем, удирдлага, нийцлийн туслах", icon: Activity, section: "ai" as Section },
  { label: "Гишүүний идэвх, оролцоо", description: "Өөрийн оролцоо, баталгаажсан үйл ажиллагааны түүх", icon: Activity, section: "engagement" as Section },
];

function App() {
  const [active, setActive] = useState<Section>("home");
  const [menuOpen, setMenuOpen] = useState(false);
  const current = navItems.find((item) => item.id === active) ?? navItems[0];

  const navigate = (section: Section) => {
    setActive(section);
    setMenuOpen(false);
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
           ) : active === "engagement" ? (
            <section className="module-view">
              <div className="module-view-icon"><Activity size={28} /></div>
              <div className="eyebrow">MEMBER ENGAGEMENT</div>
              <h1>Гишүүний идэвх, оролцоо</h1>
              <p>Гишүүн өөрийн санал асуулга, сургалт, хурал, мэдээлэлтэй танилцсан болон бусад баталгаажсан оролцооны түүхээ нэг дороос харна.</p>
              <div className="notice"><div className="notice-icon"><ShieldCheck size={20} /></div><div><strong>Гишүүний хувийн мэдээлэл хамгаалагдсан</strong><p>Энэ дэлгэц одоогоор туршилтын танилцуулга. Нэвтрэлт болон OT Union Hub-ийн баталгаажсан холболт бэлэн болсны дараа зөвхөн тухайн гишүүний өөрийн мэдээллийг харуулна.</p></div></div>
              <div className="bottom-grid">
                <div className="info-panel"><div className="panel-icon"><Activity size={19} /></div><div><strong>Идэвхийн бүртгэл</strong><p>Үйл ажиллагаа бүр эх сурвалж, огноо, давхар бүртгэлээс хамгаалах дугаартай хадгалагдана.</p></div></div>
                <div className="info-panel"><div className="panel-icon"><ShieldCheck size={19} /></div><div><strong>Шударга үнэлгээ</strong><p>Онооны журам батлагдахаас өмнө оноо олгохгүй. Гишүүн бүр өөрийн бүртгэлийг шалгах боломжтой байна.</p></div></div>
              </div>
              <button className="back-link" onClick={() => navigate("home")}>← Нүүр хуудас руу буцах</button>
            </section>
          ) : active === "documents" ? (
            <DocumentsModule />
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
