/** OT UNION document register API adapter. Uses same-origin secure session only. */
const API_BASE = document.querySelector('meta[name="ot-union-api-base"]')?.content?.trim().replace(/\/$/, "") || "";

export class DocumentApiError extends Error {
  constructor(message, status = 0, code = "network_error") {
    super(message);
    this.name = "DocumentApiError";
    this.status = status;
    this.code = code;
  }
}

async function request(path, { method = "GET", body, signal } = {}) {
  if (!API_BASE) throw new DocumentApiError("API болон хамгаалагдсан нэвтрэлтийн холболт тохируулагдаагүй.", 503, "not_ready");
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method,
      credentials: "same-origin",
      cache: "no-store",
      redirect: "error",
      headers: { Accept: "application/json", ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
      signal,
    });
  } catch (error) {
    if (error?.name === "AbortError") throw error;
    throw new DocumentApiError("Сервертэй холбогдож чадсангүй.", 0, "network_error");
  }
  if (response.status === 401) throw new DocumentApiError("Нэвтрэх шаардлагатай.", 401, "unauthenticated");
  if (response.status === 403) throw new DocumentApiError("Танд баримт бичгийн энэ үйлдлийг хийх эрх алга.", 403, "forbidden");
  if (response.status === 503) throw new DocumentApiError("Нэвтрэлтийн эсвэл серверийн тохиргоо хүлээгдэж байна.", 503, "not_ready");
  if (!response.ok) {
    let message = "Сервер хүсэлтийг боловсруулж чадсангүй.";
    try { const data = await response.json(); if (typeof data.detail === "string") message = data.detail; } catch {}
    throw new DocumentApiError(message, response.status, "http_error");
  }
  if (response.status === 204) return null;
  try { return await response.json(); }
  catch { throw new DocumentApiError("Серверийн хариуны формат буруу байна.", response.status, "invalid_response"); }
}

export const listDocuments = ({ q = "", status = "", signal } = {}) => {
  const params = new URLSearchParams({ limit: "100" });
  if (q.trim()) params.set("q", q.trim());
  if (status) params.set("status", status);
  return request(`/documents?${params}`, { signal });
};

export const createDocument = payload => request("/documents", { method: "POST", body: payload });
export const updateDocumentStatus = (id, status) =>
  request(`/documents/${encodeURIComponent(id)}/status`, { method: "PATCH", body: { status } });
export const getDocumentSummary = () => request("/documents/dashboard/summary");
export const getDocumentDueItems = () => request("/documents/dashboard/due-items?days=7&limit=50");
