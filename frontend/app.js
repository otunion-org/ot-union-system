const pageInfo = {
  overview: ["Ерөнхий самбар", "Үйлдвэрчний эвлэлийн үйл ажиллагааг нэг цонхноос удирдах орчин."],
  members: ["Гишүүдийн мэдээлэл", "Тусдаа гишүүнчлэлийн application-аас ирсэн мэдээллийг эрхийн дагуу харах, хайх, тайлангаар нэгтгэх модуль. Энд гишүүн шинээр бүртгэхгүй."],
  circles: ["Тойргийн удирдлага", "9 тойргийн бүтэц, удирдлагын мэдээлэл. Гишүүний тойргийн харьяаллыг тусдаа гишүүнчлэлийн application удирдана."],
  finance: ["Санхүү, татвар", "Гишүүний татвар, орлого, зарлага, төсөв болон баталгаажуулалтын модуль."],
  documents: ["Албан бичиг, архив", "Албан бичиг, хурлын тэмдэглэл, шийдвэр, гэрээ болон цахим архив."],
  agreements: ["Хамтын гэрээ", "Хамтын гэрээний заалт, хэрэгжилтийн төлөв, нотлох баримтын хяналт."],
  cases: ["Өргөдөл, гомдол", "Гишүүдийн хүсэлт, өргөдөл, гомдлын нууцлалтай бүртгэл, шийдвэрлэлтийн явц."],
  legal: ["Хууль зүйн туслалцаа, хэрэг", "Гишүүний хүсэлтээс хэрэг хаах хүртэлх 12 стандарт маягтын ажлын орчин."],
  "information-requests": ["Хамтын хэлэлцээний мэдээлэл хүсэлт", "Хөдөлмөрийн тухай хуулийн 23.1-д нийцүүлэн мэдээлэл хүсэх, хариу болон татгалзлыг бүртгэх модуль."],
  safety: ["ХАБЭА мэдээлэл", "Аюултай нөхцөл, осол, зөрчлийн мэдээлэл болон арга хэмжээний хяналт."],
  reports: ["Тайлан, шинжилгээ", "Үйл ажиллагаа, гишүүнчлэл, санхүүгийн нэгтгэсэн тайлан, үзүүлэлт."],
  "digital-id": ["Цахим үнэмлэх, QR", "OT Union Hub-аас ирсэн цахим үнэмлэх, гэрчилгээний төлөв болон QR баталгаажуулалтын мэдээллийг эрхийн дагуу харах модуль."],
  surveys: ["Санал асуулга", "Гишүүдийн санал асуулгын агуулга, оролцоо, үр дүнгийн нэгтгэлийг харах модуль."],
  community: ["Гишүүдийн оролцоо", "OT Union Hub-ийн гишүүдийн булан, оролцооны үзүүлэлт болон зөвшөөрөгдсөн агуулгын хяналт."],
  communications: ["Мэдээлэл, контент", "evlel.mn болон OT UNION-ийн мэдээллийн сувгуудын редакц, нийтлэл, контентын календарь."],
  hr: ["Хорооны хүний нөөц", "Хорооны ажилтны үүрэг, ажлын гүйцэтгэл, үнэлгээ болон сургалтын мэдээлэл."],
  integration: ["OT Union Hub холболт", "Гишүүнчлэлийн эх апптай сервер хоорондын зөвхөн унших API холболтын төлөв, синхрончлолын хяналт. Одоогоор бодит синхрончлол идэвхгүй."],
  "sector-strategy": ["Уул уурхайн салбарын 50% стратеги", "Гишүүнчлэлийн хамрах хүрээг өргөжүүлэх, гэрээт ажилтнуудын эрх ашгийг хамгаалах, салбарын хамтын ажиллагаа болон KPI хяналт."],
  "ai-center": ["AI ухаалаг туслах төв", "Хууль, хамтын гэрээ, баримт бичиг, гишүүдийн санал, тайлан шинжилгээнд зориулсан нэгдсэн AI ажлын орчин."]
};

Object.assign(pageInfo, {
 command:["Ухаалаг удирдлагын төв","Хорооны ажлын явц, хугацаа, хариуцагч, эрсдэлийн нэгдсэн хяналт."],
 compliance:["Хамтын гэрээний хэрэгжилтийн хяналт","84 заалтын биелэлт, нотлох баримт, хугацааны хяналт."],
 disputes:["Хууль зүйн хэрэг, маргааны удирдлага","Хэрэг тус бүрийн материал, шүүхийн тов, шийдвэрлэлтийн түүх."],
 safetyhub:["Уурхайчны аюулгүй байдлын мэдээллийн төв","Аюултай нөхцөл, осол, зөрчлийн мэдээлэл ба арга хэмжээний хяналт."],
 tasks:["Ухаалаг даалгавар, шийдвэрийн систем","Хурлын шийдвэрээс даалгавар үүсгэж, биелэлтийг хянах."],
 insights:["Гишүүдийн саналын ухаалаг шинжилгээ","Санал хүсэлтийг сэдэв, давтамжаар нэгтгэх."],
 signatures:["Цахим баримт бичиг, гарын үсгийн төв","Баримтын хувилбар, баталгаажуулалт, гарын үсгийн төлөв."],
 transparency:["Санхүүгийн ил тод байдлын систем","Төсөв, орлого, зарлага, баримт, аудитын мөр."],
 newsroom:["Эвлэл.мн редакцын удирдлага","Нийтлэлийн төлөвлөгөө, редакцын хяналт, календарь."],
 performance:["Ажилтны гүйцэтгэлийн үнэлгээ","Ажлын төлөвлөгөө, KPI, хагас жилийн үнэлгээ."],
 knowledge:["OT UNION AI мэдлэгийн сан","Баталгаатай баримтаас эх сурвалжтай хайлт хийх орчин."],
 circlepulse:["Тойргийн амьд ажиллагааны самбар","9 тойргийн идэвх, санал, хурал, асуудлын тайлан."]
});

const navButtons = [...document.querySelectorAll("[data-view]")];
const content = document.querySelector(".content");
const initialContent = content.innerHTML;

function animateWorkspace() {
  content.classList.remove("is-entering");
  void content.offsetWidth;
  content.classList.add("is-entering");
}

function openView(key) {
  const info = pageInfo[key] || pageInfo.overview;
  navButtons.forEach(button => button.classList.toggle("active", button.dataset.view === key));
  document.getElementById("crumbTitle").textContent = info[0];
  const pageTitle = document.getElementById("pageTitle");
  const pageDescription = document.getElementById("pageDescription");
  if (pageTitle) pageTitle.textContent = info[0];
  if (pageDescription) pageDescription.textContent = info[1];

  if (key === "overview") {
    content.innerHTML = initialContent;
    bindNavigation();
    animateWorkspace();
    return;
  }

  // Replace the dashboard view with the selected module.
  // Previously the module was appended below the dashboard, making it appear
  // as if navigation did nothing on a phone.
  content.innerHTML = "";
  const section = document.createElement("section");
  section.className = "module-placeholder";
  const heading = document.createElement("h2");
  heading.textContent = info[0];
  const description = document.createElement("p");
  description.textContent = info[1];
  const state = document.createElement("span");
  state.className = "module-state";
  state.textContent = "Дараагийн хөгжүүлэлтийн шатанд API-тай холбогдоно";
  section.append(heading, description, state);

  if (window.OTUnionInnovation && window.OTUnionInnovation.render(section, key)) {
    content.append(section);
    animateWorkspace();
    setMobileMenu(false);
    section.scrollIntoView({ behavior: "auto", block: "start" });
    return;
  }

  if (key === "legal") {
    renderLegalWorkspace(section);
  }

  if (key === "information-requests") {
    renderInformationRequestWorkspace(section);
  }

  if (key === "sector-strategy") {
    renderSectorStrategyWorkspace(section);
  }

  if (key === "ai-center") {
    renderAiCenter(section);
  }

  if (key === "integration") {
    const details = document.createElement("div");
    details.className = "integration-details";
    const statusCard = document.createElement("div");
    statusCard.className = "notice";
    const statusText = document.createElement("div");
    const statusTitle = document.createElement("strong");
    statusTitle.textContent = "Холболтын бэлтгэл хийгдсэн · Бодит синхрончлол идэвхгүй";
    const statusDescription = document.createElement("p");
    statusDescription.textContent = "Alpha Fox-оос API-ийн албан ёсны баримт болон зөвхөн унших эрхтэй серверийн токен ирсний дараа бодит холболтыг туршина.";
    statusText.append(statusTitle, statusDescription);
    statusCard.append(statusText);
    details.append(statusCard);

    const endpointCard = document.createElement("div");
    endpointCard.className = "panel";
    const endpointHeading = document.createElement("h2");
    endpointHeading.textContent = "Дотоод бэлэн байдлын API";
    const endpoint = document.createElement("code");
    endpoint.textContent = "GET /api/v1/integrations/ot-union-hub/status";
    const endpointNote = document.createElement("p");
    endpointNote.textContent = "integrations:read эрх шаарддаг. Зөвхөн холболтын тохиргооны төлөв буцаана; API токен болон гадаад URL харуулахгүй.";
    endpointCard.append(endpointHeading, endpoint, endpointNote);
    details.append(endpointCard);

    const rulesCard = document.createElement("div");
    rulesCard.className = "panel";
    const rulesHeading = document.createElement("h2");
    rulesHeading.textContent = "Мэдээллийн урсгалын зарчим";
    const rules = document.createElement("ul");
    [
      "OT Union Hub нь гишүүнчлэлийн үндсэн бүртгэлийн эх сурвалж.",
      "OT UNION удирдлагын систем гишүүний мэдээллийг зөвхөн эрхийн дагуу уншина.",
      "Гишүүн шинээр бүртгэх, мэдээлэл засах, төлөв болон тойрог өөрчлөх үйлдэл энд байхгүй.",
      "Нууц токен зөвхөн backend орчинд хадгалагдана."
    ].forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      rules.append(li);
    });
    rulesCard.append(rulesHeading, rules);
    details.append(rulesCard);
    section.append(details);
  }

  content.append(section);
  animateWorkspace();
  setMobileMenu(false);
  section.scrollIntoView({ behavior: "smooth", block: "start" });
}

function bindNavigation() {
  document.querySelectorAll("[data-view]").forEach(button => {
    button.addEventListener("click", () => openView(button.dataset.view));
  });
}
bindNavigation();

const sidebar = document.getElementById("sidebar");
const menuToggle = document.getElementById("menuToggle");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");

function setMobileMenu(open) {
  sidebar.classList.toggle("open", open);
  sidebarBackdrop.classList.toggle("visible", open);
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Цэс хаах" : "Цэс нээх");
  document.body.classList.toggle("menu-open", open);
}

menuToggle.setAttribute("aria-controls", "sidebar");
menuToggle.setAttribute("aria-expanded", "false");
menuToggle.addEventListener("click", () => {
  setMobileMenu(!sidebar.classList.contains("open"));
});
sidebarBackdrop.addEventListener("click", () => setMobileMenu(false));
document.addEventListener("keydown", event => {
  if (event.key === "Escape") setMobileMenu(false);
});
document.querySelectorAll("#sidebar [data-view]").forEach(button => {
  button.addEventListener("click", () => setMobileMenu(false));
});

const legalForms = [
  {code:"LEG-MEM-001",name:"Гишүүний хууль зүйн туслалцаа хүсэх маягт",group:"Гишүүний хүсэлт",fields:[["Гишүүний ID","memberId","text"],["Холбоо барих утас","phone","tel"],["Асуудлын төрөл","issueType","select","Ажлаас чөлөөлөлт|Цалин хөлс|Үйлдвэрлэлийн осол|Хөдөлмөрийн нөхцөл|Дарамт, ялгаварлан гадуурхалт|Хамтын гэрээ|Бусад"],["Үйл явдал болсон огноо","eventDate","date"],["Асуудлын тайлбар","description","textarea"],["Хүсэж буй туслалцаа","requestedHelp","textarea"]]},
  {code:"LEG-MEM-002",name:"Төлөөлүүлэх зөвшөөрөл",group:"Гишүүний хүсэлт",fields:[["Гишүүний ID","memberId","text"],["Төлөөлөгчийн нэр","representative","text"],["Холбогдох хэрэг","caseId","text"],["Төлөөллийн хүрээ","scope","textarea"],["Хүчинтэй хугацаа хүртэл","validUntil","date"],["Зөвшөөрлийн тэмдэглэл","consentNote","textarea"]]},
  {code:"LEG-MEM-003",name:"Итгэмжлэлийн бүртгэл",group:"Гишүүний хүсэлт",fields:[["Итгэмжлэлийн дугаар","powerNo","text"],["Итгэмжлэл олгогч","grantor","text"],["Итгэмжлэгдсэн төлөөлөгч","attorney","text"],["Олгосон огноо","issuedDate","date"],["Дуусах огноо","expiryDate","date"],["Эрхийн хүрээ","scope","textarea"]]},
  {code:"LEG-CASE-001",name:"Хэрэг нээх хуудас",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Гишүүний ID","memberId","text"],["Ажил олгогч / тал","otherParty","text"],["Маргааны төрөл","caseType","select","158.1 — шууд шүүх|158.2 — урьдчилан шийдвэрлэх боломжгүй|154 — урьдчилан шийдвэрлэх|Бусад"],["Үйл явдлын огноо","eventDate","date"],["Товч агуулга","summary","textarea"]]},
  {code:"LEG-CASE-002",name:"Хэргийн анхан шатны үнэлгээ",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хэрэглэх хуулийн заалт","legalBasis","text"],["Харьяалал, процессын зам","jurisdiction","textarea"],["Эрсдэлийн үнэлгээ","risk","select","Бага|Дунд|Өндөр|Яаралтай"],["Дутуу баримт","missingEvidence","textarea"],["Хуульчийн анхан дүгнэлт","legalOpinion","textarea"]]},
  {code:"LEG-CASE-003",name:"Нотлох баримтын жагсаалт",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Баримтын нэр","evidenceName","text"],["Баримтын төрөл","evidenceType","text"],["Огноо","evidenceDate","date"],["Эх сурвалж","source","text"],["Нотлох үйл баримт","proves","textarea"],["Файлын холбоос / архивын дугаар","fileRef","text"]]},
  {code:"LEG-CASE-004",name:"Хугацааны хяналтын хуудас",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хуулийн зүйл, заалт","legalBasis","text"],["Хугацаа эхлэх үйл явдал","triggerEvent","text"],["Эхлэх огноо","startDate","date"],["Хугацааны хоног","durationDays","number"],["Хугацаа дуусах өдөр","dueDate","date"],["Хариуцсан ажилтан","owner","text"],["Хуульчийн баталгаажуулалт","lawyerApproval","select","Урьдчилсан тооцоо|Хянаж байна|Баталгаажсан|Тодруулга шаардлагатай"],["Хуульчийн тайлбар","lawyerNote","textarea"]]},
  {code:"LEG-CASE-005",name:"Хэрэг хариуцагч томилох шийдвэр",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Шийдвэрийн дугаар","decisionNo","text"],["Томилогдсон ажилтан","assignee","text"],["Хяналтын хуульч","lawyer","text"],["Томилсон огноо","appointedDate","date"],["Үүрэг, эрх хэмжээ","mandate","textarea"]]},
  {code:"LEG-CASE-006",name:"Хэргийн явцын тайлан",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Тайлант огноо","reportDate","date"],["Хийгдсэн ажиллагаа","actions","textarea"],["Ирсэн хариу, шийдвэр","response","textarea"],["Дараагийн алхам","nextStep","textarea"],["Дараагийн хугацаа","nextDueDate","date"]]},
  {code:"LEG-CASE-007",name:"Хэрэг хаах, хүлээлцэх акт",group:"Хэргийн удирдлага",fields:[["Хэргийн дугаар","caseNo","text"],["Хаах үндэслэл","closureReason","textarea"],["Үр дүн","outcome","textarea"],["Гишүүнд мэдэгдсэн огноо","notifiedDate","date"],["Үлдсэн үүрэг","openObligations","textarea"],["Архивын дугаар","archiveRef","text"]]},
  {code:"LEG-REP-001",name:"Улирлын хууль зүйн тайлан",group:"Тайлан, аудит",fields:[["Тайлант улирал","period","text"],["Ирсэн хүсэлтийн тоо","requests","number"],["Нээсэн хэргийн тоо","openedCases","number"],["Хаасан хэргийн тоо","closedCases","number"],["Хугацаа хэтэрсэн тохиолдол","overdueCases","number"],["Гол эрсдэл, санал","risks","textarea"]]},
  {code:"LEG-AUD-001",name:"Хууль зүйн үйл ажиллагааны дотоод аудит",group:"Тайлан, аудит",fields:[["Аудитын дугаар","auditNo","text"],["Хамрах хугацаа","period","text"],["Шалгасан хэрэг / маягтын ID","sampleIds","textarea"],["Илэрсэн зөрчил","findings","textarea"],["Эрсдэлийн түвшин","risk","select","Бага|Дунд|Өндөр|Ноцтой"],["Залруулах арга хэмжээ","correctiveAction","textarea"],["Хариуцагч, дуусах хугацаа","ownerDue","text"]]}
];

function renderLegalWorkspace(section) {
  const storedKey = "otunion_legal_forms_demo_v1";
  let records = [];
  try { records = JSON.parse(localStorage.getItem(storedKey) || "[]"); } catch (_) { records = []; }
  const title = document.createElement("h2");
  title.textContent = "Хууль зүйн туслалцаа ба хэргийн удирдлага";
  const note = document.createElement("div");
  note.className = "notice";
  note.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Туршилтын веб хувилбар — зөвхөн энэ төхөөрөмжид хадгална</strong><p>Энэ preview нь backend, нэвтрэлт, серверийн хамгаалалттай холбогдоогүй. Бодит гишүүний нэр, утас, хэрэг, эрүүл мэнд, нотлох баримт оруулахгүй. Маягтын туршилтын өгөгдөл Chrome-ийн local storage-д хадгалагдана.</p></div>";
  section.append(title,note);
  const summary=document.createElement("div"); summary.className="legal-summary";
  summary.innerHTML="<div><b>12</b><span>Стандарт маягт</span></div><div><b>"+records.length+"</b><span>Энэ төхөөрөмжийн туршилтын бүртгэл</span></div><div><b>Хуульчийн хяналт</b><span>Хугацаа эцэслэн батлах шаардлагатай</span></div>";
  section.append(summary);
  const layout=document.createElement("div"); layout.className="legal-layout";
  const list=document.createElement("div"); list.className="legal-list";
  const formPanel=document.createElement("div"); formPanel.className="legal-form-panel";
  const form=document.createElement("form"); form.className="legal-form";
  const heading=document.createElement("h3"); heading.textContent="Маягт сонгоно уу";
  const sub=document.createElement("p"); sub.textContent="Зүүн талын жагсаалтаас маягт сонгоод туршилтын бүртгэл үүсгэнэ.";
  form.append(heading,sub);
  function showForm(item) {
    form.innerHTML="";
    const h=document.createElement("h3"); h.textContent=item.code+" · "+item.name; form.append(h);
    const desc=document.createElement("p"); desc.textContent="Талбаруудыг бөглөөд туршилтын бүртгэл хадгална."; form.append(desc);
    item.fields.forEach(([label,name,type,opts])=>{
      const wrap=document.createElement("label"); wrap.className="legal-field"; wrap.textContent=label;
      let input;
      if(type==="textarea"){input=document.createElement("textarea");input.rows=3;}
      else if(type==="select"){input=document.createElement("select"); const blank=document.createElement("option");blank.value="";blank.textContent="Сонгох";input.append(blank);opts.split("|").forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;input.append(o);});}
      else {input=document.createElement("input");input.type=type;}
      input.name=name; input.required=["caseNo","memberId","legalBasis","dueDate"].includes(name); wrap.append(input); form.append(wrap);
    });
    const save=document.createElement("button");save.type="submit";save.className="legal-save";save.textContent="Туршилтын бүртгэл хадгалах";form.append(save);
    form.onsubmit=(ev)=>{ev.preventDefault();const data=Object.fromEntries(new FormData(form).entries());records.push({id:item.code+"-"+Date.now(),code:item.code,name:item.name,createdAt:new Date().toISOString(),data});localStorage.setItem(storedKey,JSON.stringify(records));renderRecords();save.textContent="Хадгаллаа ✓";};
  }
  legalForms.forEach(item=>{
    const btn=document.createElement("button");btn.type="button";btn.className="legal-form-choice";btn.innerHTML="<b>"+item.code+"</b><span>"+item.name+"</span>";
    btn.addEventListener("click",()=>showForm(item));list.append(btn);
  });
  const recordsBox=document.createElement("div");recordsBox.className="legal-records";
  function renderRecords(){recordsBox.innerHTML="<h3>Туршилтын бүртгэлүүд</h3>";if(!records.length){const p=document.createElement("p");p.textContent="Одоогоор туршилтын бүртгэл алга.";recordsBox.append(p);return;}records.slice().reverse().forEach(r=>{const row=document.createElement("div");row.className="legal-record";const b=document.createElement("b");b.textContent=r.code+" · "+r.name;const small=document.createElement("small");small.textContent=new Date(r.createdAt).toLocaleString("mn-MN");row.append(b,small);recordsBox.append(row);});}
  formPanel.append(form,recordsBox);layout.append(list,formPanel);section.append(layout);renderRecords();
}


function renderInformationRequestWorkspace(section) {
  const storageKey = "otunion_information_requests_demo_v1";
  let requests = [];
  try { requests = JSON.parse(localStorage.getItem(storageKey) || "[]"); } catch (_) { requests = []; }
  const title = document.createElement("h2");
  title.textContent = "Хамтын хэлэлцээний мэдээлэл хүсэлт";
  const notice = document.createElement("div");
  notice.className = "notice";
  notice.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Туршилтын горим</strong><p>Энэ preview-д оруулсан мэдээлэл зөвхөн энэ төхөөрөмжийн browser-д хадгалагдана. Бодит компанийн нууц, ажилтны хувийн мэдээлэл, баримт бичиг бүү оруул.</p></div>";
  section.append(title, notice);

  const panel = document.createElement("div");
  panel.className = "legal-form-panel";
  const form = document.createElement("form");
  form.className = "legal-form";
  const heading = document.createElement("h3");
  heading.textContent = "Мэдээлэл хүсэх бүртгэл";
  form.append(heading);

  const fields = [
    ["Шалгах асуудлын зорилго", "purpose", "textarea"],
    ["Хамтын гэрээний бүлэг, зүйл, заалт", "agreementClause", "text"],
    ["Мэдээлэл хамрах эхлэх огноо", "periodStart", "date"],
    ["Мэдээлэл хамрах дуусах огноо", "periodEnd", "date"],
    ["Хүсэж буй мэдээлэл (нэг мөрөнд нэг зүйл)", "requestedItems", "textarea"],
    ["Нууцлалын ангилал", "confidentiality", "select"]
  ];
  fields.forEach(([label, name, type]) => {
    const wrap = document.createElement("label");
    wrap.className = "legal-field";
    wrap.textContent = label;
    let input;
    if (type === "textarea") { input = document.createElement("textarea"); input.rows = 3; }
    else if (type === "select") {
      input = document.createElement("select");
      [["aggregated_anonymized","Нэгтгэсэн, нэргүйжүүлсэн"],["open","Нээлттэй"],["restricted","Хязгаарлагдмал"],["confidential","Нууц — эрх зүйн үндэслэл шаардлагатай"]].forEach(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;input.append(o);});
    } else { input = document.createElement("input"); input.type = type; }
    input.name = name;
    input.required = true;
    wrap.append(input);
    form.append(wrap);
  });
  const lawful = document.createElement("p");
  lawful.className = "field-hint";
  lawful.textContent = "Зорилго: зөвхөн хамтын хэлэлцээ болон хамтын гэрээний хэрэгжилтийн хяналт. Хүсэлтийн хугацааг холбогдох хууль, гэрээ, тохиролцоонд тулган тогтооно.";
  form.append(lawful);
  const save = document.createElement("button");
  save.type = "submit";
  save.className = "legal-save";
  save.textContent = "Туршилтын хүсэлт бүртгэх";
  form.append(save);
  form.addEventListener("submit", event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    if (data.periodStart > data.periodEnd) { alert("Эхлэх огноо дуусах огнооноос хойш байж болохгүй."); return; }
    const record = {
      id: "INFO-" + Date.now(),
      createdAt: new Date().toISOString(),
      status: "Хариу хүлээж байгаа",
      purpose: data.purpose,
      agreementClause: data.agreementClause,
      periodStart: data.periodStart,
      periodEnd: data.periodEnd,
      requestedItems: data.requestedItems.split("
").map(x=>x.trim()).filter(Boolean),
      confidentiality: data.confidentiality,
      response: "",
      refusalReason: ""
    };
    requests.push(record);
    localStorage.setItem(storageKey, JSON.stringify(requests));
    renderList();
    form.reset();
  });
  panel.append(form);
  const records = document.createElement("div");
  records.className = "legal-records";
  function renderList() {
    records.innerHTML = "<h3>Хүсэлтийн бүртгэл</h3>";
    if (!requests.length) { const p=document.createElement("p");p.textContent="Одоогоор хүсэлт бүртгээгүй.";records.append(p);return; }
    requests.slice().reverse().forEach(item=>{
      const row=document.createElement("div");row.className="legal-record";
      const name=document.createElement("b");name.textContent=item.id+" · "+item.agreementClause;
      const meta=document.createElement("small");meta.textContent=item.status+" · "+item.periodStart+" — "+item.periodEnd+" · "+new Date(item.createdAt).toLocaleString("mn-MN");
      row.append(name,meta);
      const detail=document.createElement("p");detail.textContent=item.purpose;row.append(detail);
      records.append(row);
    });
  }
  panel.append(records);
  section.append(panel);
  renderList();
}


function renderSectorStrategyWorkspace(section) {
  const key = "otunion_sector_strategy_demo_v1";
  let updates = [];
  try { updates = JSON.parse(localStorage.getItem(key) || "[]"); } catch (_) { updates = []; }
  const notice = document.createElement("div");
  notice.className = "notice";
  notice.innerHTML = "<span class='notice-symbol'>!</span><div><strong>Стратегийн ажлын модуль · Туршилтын горим</strong><p>Энэ модуль нь стратегийн зорилго, чиглэл, хэрэгжилтийн үзүүлэлтийг удирдлагын вебэд харуулна. Одоогоор зөвхөн энэ төхөөрөмжийн browser-д хадгална. Бодит гишүүдийн хувийн мэдээлэл оруулахгүй.</p></div>";
  section.append(notice);

  const intro = document.createElement("div");
  intro.className = "panel";
  const introTitle = document.createElement("h2");
  introTitle.textContent = "342 · Уул уурхайн салбарын 50%-ийн стратеги";
  const introText = document.createElement("p");
  introText.textContent = "Уул уурхайн салбарын нийт ажиллагчдын 50%-д үйлдвэрчний эвлэлийн зохион байгуулалттай хамтын төлөөлөл, эрх хамгааллын боломж хүргэх урт хугацааны зорилго. Энэ нь батлагдсан статистик биш, стратегийн зорилтот түвшин юм.";
  intro.append(introTitle, introText);
  section.append(intro);

  const pillars = [
    ["01","Гишүүнчлэлийн хамрах хүрээ","Суурь судалгаа, сайн дурын элсэлт, гишүүнчлэлийн баталгаажуулалт."],
    ["02","Гэрээт ажилтны эрх ашиг","Хөдөлмөрийн нөхцөл, цалин, ээлж, ХАБЭА, нийгмийн хамгааллын судалгаа ба дэмжлэг."],
    ["03","Салбарын хамтын ажиллагаа","Уул уурхайн үйлдвэрчний эвлэлүүдийн мэдээлэл солилцоо, хамтарсан санаачилга."],
    ["04","Хамтын хэлэлцээ","Төлөөлөх эрх, хэлэлцээний талуудын эрх зүйн үндэслэлд тулгуурласан салбарын бодлогын санал."],
    ["05","Цахим мэдээллийн дэд бүтэц","OT UNION HUB, evlel.mn болон удирдлагын системийн зөвшөөрөлтэй уялдаа."]
  ];
  const grid = document.createElement("div");
  grid.className = "metric-grid";
  pillars.forEach(([num,title,desc]) => {
    const card=document.createElement("div"); card.className="metric-card";
    const top=document.createElement("span");top.className="metric-top";
    const n=document.createElement("span");n.textContent=num;
    const badge=document.createElement("span");badge.className="metric-icon gold";badge.textContent="◎";
    top.append(n,badge);
    const h=document.createElement("strong");h.textContent=title;
    const p=document.createElement("small");p.textContent=desc;
    card.append(top,h,p);grid.append(card);
  });
  section.append(grid);

  const timeline=document.createElement("div");timeline.className="panel";
  const th=document.createElement("h2");th.textContent="2027–2030 оны хэрэгжилтийн үе шат";
  timeline.append(th);
  [["2027","Суурь судалгаа","Салбарын ажиллагчдын тоо, одоогийн эвлэлүүд, гишүүнчлэлийн баталгаатай суурь үзүүлэлт тогтоох."],["2028","Зохион байгуулалт","Гэрээт байгууллагын ажилтнуудтай сайн дурын уулзалт, мэдээлэл, хууль зүйн дэмжлэг."],["2029","Салбарын хамтын ажиллагаа","Үйлдвэрчний эвлэлүүдийн зөвлөлдөх сүлжээ, хамтарсан судалгаа, бодлогын санал."],["2030","50%-ийн зорилтот түвшин","Суурь судалгаагаар баталгаажсан нийт ажиллагчдын 50%-д хүрэх ахицыг үнэлэх."]].forEach(([year,title,desc])=>{
    const row=document.createElement("div");row.className="principle";
    const y=document.createElement("span");y.textContent=year;
    const body=document.createElement("div");const b=document.createElement("b");b.textContent=title;const p=document.createElement("small");p.textContent=desc;body.append(b,p);row.append(y,body);timeline.append(row);
  });
  section.append(timeline);

  const kpi=document.createElement("div");kpi.className="panel";
  const kh=document.createElement("h2");kh.textContent="Стратегийн KPI хяналт";
  const kp=document.createElement("p");kp.textContent="Бодит тоон суурь мэдээлэл баталгаажаагүй тул одоогоор зорилтот хувийг бодит гүйцэтгэл гэж харуулахгүй.";
  const list=document.createElement("ul");
  ["Салбарын нийт ажиллагчдын баталгаажсан тоо","Идэвхтэй, давхардаагүй ҮЭ-ийн гишүүдийн тоо","Гишүүнчлэлийн хамрах хувь","Шинээр зохион байгуулагдсан, хууль ёсоор бүртгэгдсэн эвлэл","Гэрээт ажилтнуудад үзүүлсэн эрх хамгааллын үйлчилгээ","Хамтын ажиллагааны санамж бичиг, хамтарсан судалгааны тоо"].forEach(t=>{const li=document.createElement("li");li.textContent=t;list.append(li);});
  kpi.append(kh,kp,list);section.append(kpi);

  const formPanel=document.createElement("div");formPanel.className="legal-form-panel";
  const form=document.createElement("form");form.className="legal-form";
  const fh=document.createElement("h3");fh.textContent="Хэрэгжилтийн ажлын тэмдэглэл";
  form.append(fh);
  [["Ажлын чиглэл","category","select"],["Хийгдсэн ажил / үр дүн","description","textarea"],["Хариуцсан нэгж / ажилтан","owner","text"],["Дараагийн алхам","nextStep","textarea"],["Хугацаа","dueDate","date"]].forEach(([label,name,type])=>{
    const wrap=document.createElement("label");wrap.className="legal-field";wrap.textContent=label;let input;
    if(type==="textarea"){input=document.createElement("textarea");input.rows=3;}
    else if(type==="select"){input=document.createElement("select");["Суурь судалгаа","Гишүүнчлэл","Гэрээт ажилтны эрх ашиг","Салбарын хамтын ажиллагаа","Хамтын хэлэлцээ","Цахим систем","KPI хяналт"].forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;input.append(o);});}
    else{input=document.createElement("input");input.type=type;}
    input.name=name;input.required=true;wrap.append(input);form.append(wrap);
  });
  const save=document.createElement("button");save.type="submit";save.className="legal-save";save.textContent="Тэмдэглэл хадгалах";form.append(save);
  form.addEventListener("submit",ev=>{ev.preventDefault();const data=Object.fromEntries(new FormData(form).entries());updates.push({id:"STR-"+Date.now(),createdAt:new Date().toISOString(),...data});localStorage.setItem(key,JSON.stringify(updates));form.reset();renderUpdates();});
  const records=document.createElement("div");records.className="legal-records";
  function renderUpdates(){records.innerHTML="<h3>Хэрэгжилтийн тэмдэглэл</h3>";if(!updates.length){const p=document.createElement("p");p.textContent="Одоогоор тэмдэглэл алга.";records.append(p);return;}updates.slice().reverse().forEach(item=>{const row=document.createElement("div");row.className="legal-record";const b=document.createElement("b");b.textContent=item.category+" · "+item.owner;const p=document.createElement("p");p.textContent=item.description;const small=document.createElement("small");small.textContent="Хугацаа: "+item.dueDate+" · "+new Date(item.createdAt).toLocaleString("mn-MN");row.append(b,p,small);records.append(row);});}
  formPanel.append(form,records);section.append(formPanel);renderUpdates();
}



function renderAiCenter(section) {
  const tools = [
    ["legal-research","Хууль зүйн судлаач","Хуулийн заалт, хүчин төгөлдөр эх сурвалж, хэрэглэх нөхцөлийг ялгаж тайлбарла."],
    ["case-review","Маргаан, хэргийн шинжээч","Үйл баримт, нотлох баримт, хугацаа, процессын эрсдэлийг бүтэцтэй шинжил."],
    ["agreement-review","Хамтын гэрээний шинжээч","Гэрээний заалт, хэрэгжилт, зөрүү, шаардлагатай нотлох баримтыг харьцуул."],
    ["document-drafter","Албан бичиг боловсруулагч","Албан бичгийн зорилго, үндэслэл, шаардлага, хугацаа, хавсралтыг боловсруул."],
    ["meeting-assistant","Хурал, хэлэлцээний туслах","Хэлэлцэх асуудал, тэмдэглэл, шийдвэр, үүрэг даалгаврыг цэгцэл."],
    ["policy-builder","Бодлого, дүрмийн туслах","Бодлого, дүрэм, стратеги, хэрэгжүүлэх төлөвлөгөөний төсөл гарга."],
    ["analytics","Ухаалаг дата шинжилгээ","Өгөгдлийн чиг хандлага, KPI, эрсдэл, дүгнэлтийг тайлбарла."],
    ["voice-of-members","Гишүүдийн саналын шинжилгээ","Санал хүсэлтийг сэдэв, давтамж, нөлөөлөл, шийдвэрлэх арга хэмжээгээр ангил."],
    ["safety-insights","ХАБЭА эрсдэлийн шинжилгээ","Аюул, осол, зөрчлийн давтагдах шалтгаан ба урьдчилан сэргийлэх арга хэмжээг тодорхойл."],
    ["knowledge-base","ҮЭХ мэдлэгийн сан","Өгсөн баталгаатай баримтаас асуултад хариулж, эх сурвалжийн заалтыг дурд."],
    ["translation","Орчуулга, найруулга","Утгыг алдагдуулахгүйгээр албан, мэргэжлийн найруулгаар орчуулж зас."],
    ["workflow-ai","Ухаалаг ажлын урсгал","Ажлыг үе шат, хариуцагч, хугацаа, хамаарал, үр дүнгээр төлөвлө."]
  ];
  const note=document.createElement("div");note.className="notice";
  const n=document.createElement("span");n.className="notice-symbol";n.textContent="✧";
  const body=document.createElement("div");const strong=document.createElement("strong");strong.textContent="OT UNION · AI ажлын төв";
  const p=document.createElement("p");p.textContent="Бодит AI хариулт авахын тулд хамгаалалттай backend, AI_API_KEY болон нэвтрэлтийн үйлчилгээ идэвхтэй байх шаардлагатай. API түлхүүрийг энэ хуудсанд бүү оруул.";
  body.append(strong,p);note.append(n,body);section.append(note);
  const panel=document.createElement("section");panel.className="panel";
  const h=document.createElement("h2");h.textContent="Ухаалаг туслахаа сонгох";
  const select=document.createElement("select");select.className="legal-field";
  tools.forEach(([id,title])=>{const o=document.createElement("option");o.value=id;o.textContent=title;select.append(o);});
  const taskLabel=document.createElement("label");taskLabel.className="legal-field";taskLabel.textContent="Даалгавар / асуулт";
  const task=document.createElement("textarea");task.rows=6;task.placeholder="Жишээ: Хамтын гэрээний хэрэгжилтийг үнэлэх шалгуур гарга...";
  taskLabel.append(task);
  const contextLabel=document.createElement("label");contextLabel.className="legal-field";contextLabel.textContent="Нэмэлт нөхцөл, баримтын товч агуулга (заавал биш)";
  const context=document.createElement("textarea");context.rows=4;context.placeholder="Нууц болон хувийн мэдээлэл оруулахгүй.";
  contextLabel.append(context);
  const actions=document.createElement("div");actions.className="form-actions";
  const send=document.createElement("button");send.type="button";send.className="legal-save";send.textContent="AI-д илгээх";
  const copy=document.createElement("button");copy.type="button";copy.className="secondary-button";copy.textContent="Хариуг хуулах";
  actions.append(send,copy);
  const output=document.createElement("textarea");output.rows=12;output.readOnly=true;output.placeholder="AI-ийн бодит хариу энд гарна.";
  const status=document.createElement("p");status.className="module-state";status.textContent="Холболтын төлөв: backend сервер болон эрхийн тохиргоо шаардлагатай.";
  send.addEventListener("click",async()=>{
    if(!task.value.trim()){status.textContent="Эхлээд даалгавраа бичнэ үү.";return;}
    const apiBase="https://api.otunion.org";
    send.disabled=true;send.textContent="AI боловсруулж байна...";status.textContent="Сервертэй холбогдож байна...";
    try{
      const response=await fetch(apiBase+"/api/v1/ai/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({assistant:select.value,task:task.value.trim(),context:context.value.trim()})});
      const data=await response.json().catch(()=>({}));
      if(!response.ok){const detail=data.detail||("HTTP "+response.status);throw new Error(detail);}
      output.value=data.answer||"AI хариу буцаасангүй.";
      status.textContent="Амжилттай · "+(data.model||"AI загвар");
    }catch(error){
      status.textContent="Холболт амжилтгүй: "+(error.message||"серверт хүрсэнгүй")+". Backend, HTTPS, CORS болон нэвтрэлтийн тохиргоог шалгана уу.";
    }finally{send.disabled=false;send.textContent="AI-д илгээх";}
  });
  copy.addEventListener("click",async()=>{if(!output.value){status.textContent="Хуулах AI хариу алга байна.";return;}try{await navigator.clipboard.writeText(output.value);status.textContent="AI хариуг хууллаа.";}catch(_){output.focus();output.select();status.textContent="Текстийг сонголоо. Copy командыг ашиглана уу."; }});
  panel.append(h,select,taskLabel,contextLabel,actions,output,status);section.append(panel);
}
