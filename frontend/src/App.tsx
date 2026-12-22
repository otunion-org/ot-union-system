import { useEffect, useState } from "react";
import DocumentsModule from "./DocumentsModule";
import GovernanceMeetingsModule from "./GovernanceMeetingsModule";
import EngagementModule from "./EngagementModule";
import AnalyticsModule from "./AnalyticsModule";
import MembershipExitModule from "./MembershipExitModule";
import WorkspaceModule from "./WorkspaceModule";
import SafetyModule from "./SafetyModule";
import SignatureModule from "./SignatureModule";
import LeadershipModule from "./LeadershipModule";
import {
  Activity, BookOpen, CalendarDays, ChevronRight, CircleHelp,
  FileText, Handshake, Home, Landmark, Menu, ShieldCheck,
  Wallet, X
} from "lucide-react";

type Section = "home" | "documents" | "meetings" | "cooperation" | "reports" | "plans" | "agreement" | "finance" | "law" | "ai" | "engagement" | "analytics" | "membership" | "safety" | "signature" | "leadership";

const navItems: { id: Section; label: string; icon: typeof Home }[] = [
  { id: "home", label: "Нүүр хуудас", icon: Home },
  { id: "documents", label: "Бичиг баримт", icon: FileText },
  { id: "meetings", label: "Хурал, уулзалт", icon: CalendarDays },
  { id: "leadership", label: "Удирдлага, эрхийн бүртгэл", icon: ShieldCheck },
  { id: "cooperation", label: "Хамтын ажиллагаа", icon: Handshake },
  { id: "reports", label: "Ажлын тайлан", icon: Activity },
  { id: "plans", label: "Ажлын төлөвлөгөө", icon: BookOpen },
  { id: "agreement", label: "Хамтын гэрээ", icon: FileText },
  { id: "finance", label: "Санхүү", icon: Wallet },
  { id: "law", label: "Хууль, эрх зүй", icon: Landmark },
  { id: "ai", label: "AI туслахууд", icon: Activity },
  { id: "engagement", label: "Гишүүний идэвх", icon: Activity },
  { id: "analytics", label: "Статистик, аналитик", icon: Activity },
  { id: "membership", label: "Гишүүнчлэлийн хүсэлт", icon: ShieldCheck },
  { id: "safety", label: "ХАБЭА, эрсдэлийн бүртгэл", icon: ShieldCheck },
  { id: "signature", label: "Цахим гарын үсэг", icon: ShieldCheck },
];

const cards = [
  { label: "Бичиг баримтын сан", description: "Ирсэн, явсан бичиг, шийдвэр, гэрээ", icon: FileText, section: "documents" as Section },
  { label: "Хурал, уулзалт", description: "Хуваарь, тэмдэглэл, шийдвэр, үүрэг", icon: CalendarDays, section: "meetings" as Section },
  { label: "Удирдлага, эрхийн бүртгэл", description: "Тэргүүлэгчдийн системийн эрх, хүчинтэй хугацаа", icon: ShieldCheck, section: "leadership" as Section },
  { label: "Хамтын ажиллагаа", description: "Байгууллагын харилцаа, хамтарсан ажил", icon: Handshake, section: "cooperation" as Section },
  { label: "Ажлын тайлан", description: "Сар, улирал, жилийн тайлан", icon: Activity, section: "reports" as Section },
  { label: "Ажлын төлөвлөгөө", description: "Зорилт, эзэн, хугацаа, биелэлт", icon: BookOpen, section: "plans" as Section },
  { label: "Хамтын гэрээ", description: "Заалтын хэрэгжилт, хяналт, санал хүсэлт", icon: FileText, section: "agreement" as Section },
  { label: "Санхүү, тайлан", description: "Орлого, зарлага, төсөв, аудитын мөр", icon: Wallet, section: "finance" as Section },
  { label: "Хууль, эрх зүй", description: "Монгол болон олон улсын хөдөлмөрийн эрх зүй", icon: Landmark, section: "law" as Section },
  { label: "AI мэргэжилтнүүд", description: "Хууль, систем, удирдлага, нийцлийн туслах", icon: Activity, section: "ai" as Section },
  { label: "Гишүүний идэвх, оролцоо", description: "Өөрийн оролцоо, баталгаажсан үйл ажиллагааны түүх", icon: Activity, section: "engagement" as Section },
  { label: "Статистик, аналитик", description: "Нас, хүйс, идэвхтэй цаг, контентын үзүүлэлт", icon: Activity, section: "analytics" as Section },
  { label: "Гишүүнчлэлийн хүсэлт", description: "Гишүүнчлэлээс гарах хүсэлт, шийдвэрлэлтийн түүх", icon: ShieldCheck, section: "membership" as Section },
  { label: "ХАБЭА, эрсдэлийн бүртгэл", description: "Аюул, осол, эрсдэл, залруулах арга хэмжээний бүртгэл", icon: ShieldCheck, section: "safety" as Section },
  { label: "Цахим гарын үсэг", description: "Баримтын хувилбар, гарын үсгийн хүсэлт, баталгаажуулалт", icon: ShieldCheck, section: "signature" as Section },
];

function App() {
  const sectionFromHash = (): Section => {
    const value = window.location.hash.replace(/^#\/?/, "");
    return navItems.some((item) => item.id === value) ? value as Section : "home";
  };
  const [active, setActive] = useState<Section>(sectionFromHash);
  const [menuOpen, setMenuOpen] = useState(false);
  const current = navItems.find((item) => item.id === active) ?? navItems[0];

  useEffect(() => {
    const syncSection = () => setActive(sectionFromHash());
    window.addEventListener("popstate", syncSection);
    window.addEventListener("hashchange", syncSection);
    return () => {
      window.removeEventListener("popstate", syncSection);
      window.removeEventListener("hashchange", syncSection);
    };
  }, []);

  const navigate = (section: Section) => {
    setActive(section);
    setMenuOpen(false);
    const nextHash = section === "home" ? "#/home" : "#/" + section;
    if (window.location.hash !== nextHash) window.history.pushState({ section }, "", nextHash);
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
              <button key={id} type="button" aria-current={active === id ? "page" : undefined} className={`nav-item ${active === id ? "active" : ""}`} onClick={() => navigate(id)}>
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
            <EngagementModule />
          ) : active === "analytics" ? (
            <AnalyticsModule />
          ) : active === "meetings" ? (
            <GovernanceMeetingsModule />
          ) : active === "leadership" ? (
            <LeadershipModule />
          ) : active === "documents" ? (
            <DocumentsModule />
          ) : active === "membership" ? (
            <MembershipExitModule />
          ) : active === "safety" ? (
            <SafetyModule />
          ) : active === "signature" ? (
            <SignatureModule />
          ) : (
            <WorkspaceModule section={active} title={current.label} />

          )}
          <footer><span>© 2026 OT UNION</span><span>TOGETHER STRONGER · Монгол / English</span></footer>
        </main>
      </div>
      {menuOpen && <button className="scrim" aria-label="Цэс хаах" onClick={() => setMenuOpen(false)} />}
    </div>
  );
}
export default App;
