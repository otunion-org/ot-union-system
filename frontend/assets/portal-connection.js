/** OT UNION browser API adapter: same-origin BFF only; no browser token storage. */
const API_BASE = document.querySelector('meta[name="ot-union-api-base"]')?.content?.trim().replace(/\/$/, "") || "";

export class PortalApiError extends Error {
  constructor(message, status = 0, code = "network_error") {
    super(message);
    this.name = "PortalApiError";
    this.status = status;
    this.code = code;
  }
}

async function get(path, signal) {
  if (!API_BASE) {
    throw new PortalApiError("API серверийн хаяг болон хамгаалагдсан нэвтрэлтийн холболт тохируулагдаагүй байна.", 503, "not_ready");
  }
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: "GET",
      headers: { Accept: "application/json" },
      credentials: "same-origin",
      cache: "no-store",
      redirect: "error",
      signal,
    });
  } catch (error) {
    if (error?.name === "AbortError") throw error;
    throw new PortalApiError("Сервертэй холбогдож чадсангүй.", 0, "network_error");
  }
  if (response.status === 401) throw new PortalApiError("Нэвтрэх шаардлагатай.", 401, "unauthenticated");
  if (response.status === 403) throw new PortalApiError("Танд шаардлагатай эрх алга.", 403, "forbidden");
  if (response.status === 503) throw new PortalApiError("Нэвтрэлтийн үйлчилгээ хараахан тохируулагдаагүй байна.", 503, "not_ready");
  if (!response.ok) throw new PortalApiError("Сервер хүсэлтийг боловсруулж чадсангүй.", response.status, "http_error");
  try { return await response.json(); }
  catch { throw new PortalApiError("Серверийн хариуны формат буруу байна.", response.status, "invalid_response"); }
}

export async function checkPortalConnection({ signal } = {}) {
  const identity = await get("/auth/me", signal);
  if (!identity || typeof identity.subject !== "string" ||
      typeof identity.tenant_id !== "string" || !Array.isArray(identity.scopes)) {
    throw new PortalApiError("Нэвтрэлтийн мэдээллийн бүтэц буруу байна.", 200, "invalid_identity");
  }
  return { identity, canReadTasks: identity.scopes.includes("tasks:read") };
}

export async function getTaskDashboard({ signal } = {}) {
  return get("/tasks/dashboard", signal);
}

export async function getTasks({ limit = 8, signal } = {}) {
  return get(`/tasks?limit=${encodeURIComponent(limit)}`, signal);
}
