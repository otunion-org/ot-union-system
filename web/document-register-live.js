import {
  listDocuments, createDocument, updateDocumentStatus,
  getDocumentSummary, getDocumentDueItems, listDocumentVersions, uploadDocumentPdf, downloadDocumentVersion, DocumentApiError,
} from "./assets/document-register-api.js";

const $ = id => document.getElementById(id);
const statusLabels = {
  draft: "Ноорог", registered: "Бүртгэгдсэн", in_review: "Хянагдаж буй",
  assigned: "Хариуцах ажилтан томилсон", responded: "Хариу ирсэн",
  closed: "Хаасан", archived: "Архивласан",
};
const typeMap = {
  "Ирсэн албан бичиг": ["incoming", "letter", "GOV"],
  "Явуулсан албан бичиг": ["outgoing", "letter", "COR"],
  "Тушаал / шийдвэр": ["internal", "decision", "COR"],
  "Хурлын тэмдэглэл": ["internal", "minutes", "MTG"],
  "Бусад": ["internal", "other", "TMP"],
};
const state = { apiReady: false, documents: [], summary: null, dueItems: [] };

function showMessage(message, kind = "info") {
  const node = $("apiMessage");
  node.textContent = message;
  node.dataset.kind = kind;
  node.hidden = false;
}
function hideMessage() { $("apiMessage").hidden = true; }

function renderStats() {
  const summary = state.summary;
  $("totalCount").textContent = summary ? summary.total_documents : "—";
  $("openCount").textContent = summary
    ? Math.max(0, summary.total_documents - (summary.documents_by_status.closed || 0) - (summary.documents_by_status.archived || 0))
    : "—";
  $("doneCount").textContent = summary
    ? (summary.documents_by_status.closed || 0) + (summary.documents_by_status.archived || 0)
    : "—";
}

function renderDueItems() {
  const node = $("dueItems");
  node.replaceChildren();
  if (!state.dueItems.length) {
    node.textContent = "Ойрын 7 хоногт хугацаатай баримт бүртгэгдээгүй.";
    return;
  }
  for (const item of state.dueItems.slice(0, 8)) {
    const row = document.createElement("div");
    row.className = "docitem";
    const title = document.createElement("strong");
    title.textContent = `${item.document_number} · ${item.title}`;
    const meta = document.createElement("small");
    meta.textContent = item.days_until_due < 0
      ? `Хугацаа ${Math.abs(item.days_until_due)} хоногоор хэтэрсэн`
      : item.days_until_due === 0 ? "Өнөөдөр дуусах" : `${item.days_until_due} хоногийн дараа дуусах`;
    row.append(title, meta);
    node.append(row);
  }
}

function renderDocuments() {
  const query = $("search").value.trim().toLocaleLowerCase("mn");
  const filter = $("filterStatus").value;
  const rows = state.documents.filter(doc => {
    const haystack = [doc.document_number, doc.title, doc.counterparty, doc.responsible_unit]
      .filter(Boolean).join(" ").toLocaleLowerCase("mn");
    return (!query || haystack.includes(query)) && (!filter || doc.status === filter);
  });
  const root = $("records");
  root.replaceChildren();
  if (!rows.length) {
    root.textContent = "Тохирох баримт олдсонгүй.";
    return;
  }
  for (const doc of rows) {
    const card = document.createElement("article");
    card.className = "docitem";
    const top = document.createElement("div");
    top.className = "docitem-top";
    const info = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = `${doc.document_number} · ${doc.title}`;
    const sub = document.createElement("small");
    sub.textContent = `${doc.direction} · ${doc.document_date || "Огноо заагаагүй"} · ${statusLabels[doc.status] || doc.status}`;
    info.append(title, document.createElement("br"), sub);
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Баримтын төлөв өөрчлөх");
    select.dataset.id = doc.id;
    for (const [value, label] of Object.entries(statusLabels).filter(([value]) => value !== "draft")) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      option.selected = doc.status === value;
      select.append(option);
    }
    select.disabled = !["draft", "registered", "in_review", "assigned", "responded", "closed"].includes(doc.status);
    top.append(info, select);
    const meta = document.createElement("div");
    meta.className = "docmeta";
    for (const text of [
      "Харилцагч: " + (doc.counterparty || "—"),
      "Хариуцах нэгж: " + (doc.responsible_unit || "—"),
      "Хугацаа: " + (doc.due_date || "—"),
    ]) {
      const span = document.createElement("span");
      span.textContent = text;
      meta.append(span);
    }
    card.append(top, meta);
    const filePanel = document.createElement("div");
    filePanel.className = "doc-file-tools";
    const versionList = document.createElement("div");
    versionList.className = "doc-versions";
    const loadVersions = async () => {
      versionList.replaceChildren();
      try {
        const versions = await listDocumentVersions(doc.id);
        if (!versions.length) { versionList.textContent = "Файл хавсаргаагүй."; }
        for (const version of versions) {
          const line = document.createElement("div");
          line.className = "doc-version";
          const label = document.createElement("span");
          label.textContent = "Хувилбар " + version.version_number + " · " + version.change_note;
          line.append(label);
          if (version.checksum_sha256) {
            const download = document.createElement("button");
            download.type = "button";
            download.textContent = "PDF татах";
            download.addEventListener("click", async () => {
              download.disabled = true;
              try {
                const blob = await downloadDocumentVersion(doc.id, version.id);
                const url = URL.createObjectURL(blob);
                const link = document.createElement("a");
                link.href = url;
                link.download = "ot-union-" + doc.document_number.replace(/[^a-zA-Z0-9_-]/g, "_") + "-v" + version.version_number + ".pdf";
                link.click();
                window.setTimeout(() => URL.revokeObjectURL(url), 1500);
              } catch (error) { showMessage(error.message || "Файл татахад алдаа гарлаа.", "warning"); }
              finally { download.disabled = false; }
            });
            line.append(download);
          }
          versionList.append(line);
        }
      } catch (error) { versionList.textContent = "Хувилбар уншиж чадсангүй: " + (error.message || "алдаа"); }
    };
    const file = document.createElement("input");
    file.type = "file";
    file.accept = "application/pdf,.pdf";
    file.setAttribute("aria-label", "PDF файл сонгох");
    const note = document.createElement("input");
    note.type = "text";
    note.maxLength = 500;
    note.placeholder = "Хувилбарын тайлбар";
    const upload = document.createElement("button");
    upload.type = "button";
    upload.textContent = "PDF хавсаргах";
    upload.addEventListener("click", async () => {
      if (!file.files?.[0]) { showMessage("Эхлээд PDF файл сонгоно уу.", "warning"); return; }
      if (!note.value.trim()) { showMessage("Хувилбарын тайлбар оруулна уу.", "warning"); return; }
      if (file.files[0].type !== "application/pdf" || !file.files[0].name.toLowerCase().endsWith(".pdf")) {
        showMessage("Зөвхөн PDF файл хавсаргана.", "warning"); return;
      }
      upload.disabled = true;
      try {
        await uploadDocumentPdf(doc.id, file.files[0], note.value.trim());
        file.value = ""; note.value = "";
        showMessage("PDF файлыг хамгаалалттай серверт хадгаллаа.", "success");
        await loadVersions();
      } catch (error) { showMessage(error.message || "PDF хадгалахад алдаа гарлаа.", "warning"); }
      finally { upload.disabled = false; }
    });
    filePanel.append(file, note, upload, versionList);
    card.append(filePanel);
    loadVersions();
    if (doc.summary) {
      const note = document.createElement("small");
      note.textContent = doc.summary;
      card.append(note);
    }
    root.append(card);
  }
}

async function refresh() {
  try {
    const [documents, summary, dueItems] = await Promise.all([
      listDocuments({ q: $("search").value, status: $("filterStatus").value }),
      getDocumentSummary(),
      getDocumentDueItems(),
    ]);
    state.documents = documents;
    state.summary = summary;
    state.dueItems = dueItems;
    state.apiReady = true;
    renderStats();
    renderDocuments();
    renderDueItems();
    showMessage("Бодит сервертэй холбогдлоо. Бүртгэлүүд байгууллагын эрхээр хамгаалагдсан.", "success");
  } catch (error) {
    state.apiReady = false;
    if (error instanceof DocumentApiError) {
      const message = error.code === "unauthenticated" ? "Нэвтрэх шаардлагатай. Баримтын мэдээлэл хамгаалагдсан тул нэвтрэлтийн тохиргоо хүлээнэ."
        : error.code === "forbidden" ? "Таны хэрэглэгчид documents:read эрх олгогдоогүй байна."
        : error.message + " Одоогоор бодит бүртгэлийг харуулах боломжгүй.";
      showMessage(message, "warning");
    } else {
      showMessage("Баримтын мэдээлэл татахад алдаа гарлаа. Дахин оролдоно уу.", "warning");
    }
    $("totalCount").textContent = $("openCount").textContent = $("doneCount").textContent = "—";
    $("records").textContent = "API холболт баталгаажаагүй тул бодит баримтын жагсаалтыг харуулахгүй.";
    $("dueItems").textContent = "API холболт хүлээгдэж байна.";
  }
}

$("docForm").addEventListener("submit", async event => {
  event.preventDefault();
  if (!state.apiReady) {
    showMessage("Бодит бүртгэл үүсгэхийн тулд нэвтрэлт болон documents:write эрх шаардлагатай.", "warning");
    return;
  }
  const data = new FormData(event.currentTarget);
  const [direction, document_type, category_code] = typeMap[data.get("type")];
  const payload = {
    title: String(data.get("title") || "").trim(),
    direction,
    document_type,
    category_code,
    counterparty: String(data.get("party") || "").trim() || null,
    document_date: String(data.get("docDate") || "") || null,
    responsible_unit: String(data.get("owner") || "").trim() || null,
    due_date: String(data.get("dueDate") || "") || null,
    summary: String(data.get("summary") || "").trim() || null,
    classification: "internal",
  };
  try {
    await createDocument(payload);
    event.currentTarget.reset();
    showMessage("Баримтыг серверт амжилттай бүртгэлээ.", "success");
    await refresh();
  } catch (error) {
    showMessage(error instanceof DocumentApiError ? error.message : "Бүртгэл үүсгэхэд алдаа гарлаа.", "warning");
  }
});

$("records").addEventListener("change", async event => {
  const select = event.target;
  if (!select.matches("select[data-id]")) return;
  select.disabled = true;
  try {
    await updateDocumentStatus(select.dataset.id, select.value);
    showMessage("Баримтын төлөв шинэчлэгдлээ.", "success");
    await refresh();
  } catch (error) {
    showMessage(error instanceof DocumentApiError ? error.message : "Төлөв шинэчлэхэд алдаа гарлаа.", "warning");
    await refresh();
  }
});
$("search").addEventListener("input", () => {
  window.clearTimeout(window.__otDocSearchTimer);
  window.__otDocSearchTimer = window.setTimeout(refresh, 250);
});
$("filterStatus").addEventListener("change", refresh);
refresh();
