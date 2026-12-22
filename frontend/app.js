const pageInfo = {
  overview: ["Ерөнхий самбар", "Үйлдвэрчний эвлэлийн үйл ажиллагааг нэг цонхноос удирдах орчин."],
  members: ["Гишүүдийн мэдээлэл", "Тусдаа гишүүнчлэлийн application-аас ирсэн мэдээллийг эрхийн дагуу харах, хайх, тайлангаар нэгтгэх модуль. Энд гишүүн шинээр бүртгэхгүй."],
  circles: ["Тойргийн удирдлага", "9 тойргийн бүтэц, удирдлагын мэдээлэл. Гишүүний тойргийн харьяаллыг тусдаа гишүүнчлэлийн application удирдана."],
  finance: ["Санхүү, татвар", "Гишүүний татвар, орлого, зарлага, төсөв болон баталгаажуулалтын модуль."],
  documents: ["Албан бичиг, архив", "Албан бичиг, хурлын тэмдэглэл, шийдвэр, гэрээ болон цахим архив."],
  agreements: ["Хамтын гэрээ", "Хамтын гэрээний заалт, хэрэгжилтийн төлөв, нотлох баримтын хяналт."],
  cases: ["Өргөдөл, гомдол", "Гишүүдийн хүсэлт, өргөдөл, гомдлын нууцлалтай бүртгэл, шийдвэрлэлтийн явц."],
  safety: ["ХАБЭА мэдээлэл", "Аюултай нөхцөл, осол, зөрчлийн мэдээлэл болон арга хэмжээний хяналт."],
  reports: ["Тайлан, шинжилгээ", "Үйл ажиллагаа, гишүүнчлэл, санхүүгийн нэгтгэсэн тайлан, үзүүлэлт."],
  "digital-id": ["Цахим үнэмлэх, QR", "OT Union Hub-аас ирсэн цахим үнэмлэх, гэрчилгээний төлөв болон QR баталгаажуулалтын мэдээллийг эрхийн дагуу харах модуль."],
  surveys: ["Санал асуулга", "Гишүүдийн санал асуулгын агуулга, оролцоо, үр дүнгийн нэгтгэлийг харах модуль."],
  community: ["Гишүүдийн оролцоо", "OT Union Hub-ийн гишүүдийн булан, оролцооны үзүүлэлт болон зөвшөөрөгдсөн агуулгын хяналт."],
  communications: ["Мэдээлэл, контент", "evlel.mn болон OT UNION-ийн мэдээллийн сувгуудын редакц, нийтлэл, контентын календарь."],
  hr: ["Хорооны хүний нөөц", "Хорооны ажилтны үүрэг, ажлын гүйцэтгэл, үнэлгээ болон сургалтын мэдээлэл."],
  integration: ["OT Union Hub холболт", "Гишүүнчлэлийн эх апптай сервер хоорондын зөвхөн унших API холболтын төлөв, синхрончлолын хяналт. Одоогоор бодит синхрончлол идэвхгүй."]
};

const navButtons = [...document.querySelectorAll("[data-view]")];
const content = document.querySelector(".content");
const initialContent = content.innerHTML;

function openView(key) {
  const info = pageInfo[key] || pageInfo.overview;
  navButtons.forEach(button => button.classList.toggle("active", button.dataset.view === key));
  document.getElementById("crumbTitle").textContent = info[0];
  document.getElementById("pageTitle").textContent = info[0];
  document.getElementById("pageDescription").textContent = info[1];

  if (key === "overview") {
    content.innerHTML = initialContent;
    bindNavigation();
    return;
  }

  const old = content.querySelector(".module-placeholder");
  if (old) old.remove();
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
  document.getElementById("sidebar").classList.remove("open");
}

function bindNavigation() {
  document.querySelectorAll("[data-view]").forEach(button => {
    button.addEventListener("click", () => openView(button.dataset.view));
  });
}
bindNavigation();

document.getElementById("menuToggle").addEventListener("click", () => {
  document.getElementById("sidebar").classList.toggle("open");
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape") document.getElementById("sidebar").classList.remove("open");
});