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