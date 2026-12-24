import { checkPortalConnection, PortalApiError } from "./portal-connection.js";

const status = document.getElementById("apiConnectionStatus");
const detail = document.getElementById("apiConnectionDetail");

function show(state, message) {
  if (!status || !detail) return;
  status.dataset.state = state;
  status.textContent = state === "connected" ? "API холбогдсон" :
    state === "unauthenticated" ? "Нэвтрэх шаардлагатай" :
    state === "forbidden" ? "Эрхийн хязгаарлалт" :
    state === "not_ready" ? "Тохиргоо хүлээгдэж байна" : "API холбогдоогүй";
  detail.textContent = message;
}

async function initialize() {
  if (!status || !detail) return;
  show("checking", "Нэвтрэлтийн төлөвийг серверээс шалгаж байна…");
  try {
    const result = await checkPortalConnection();
    if (!result.canReadDocuments) {
      show("forbidden", "Нэвтэрсэн боловч баримт бичиг харах documents:read эрх олгогдоогүй.");
      return;
    }
    show("connected", "Нэвтрэлт баталгаажсан. Энэ preview-ийн жишээ үзүүлэлтүүд бодит API өгөгдлөөр солигдоогүй хэвээр байна.");
  } catch (error) {
    if (error instanceof PortalApiError) {
      const states = { unauthenticated: "unauthenticated", forbidden: "forbidden", not_ready: "not_ready" };
      show(states[error.code] || "offline", error.message);
      return;
    }
    show("offline", "API-ийн төлөвийг шалгах үед алдаа гарлаа.");
  }
}

initialize();
