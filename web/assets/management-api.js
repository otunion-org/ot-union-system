/**
 * OT UNION management portal API client.
 *
 * Security boundary:
 * - Uses same-origin relative API paths only.
 * - Relies on a server-side session/BFF to attach credentials.
 * - Never accepts, stores, or reads bearer tokens in browser storage.
 * - Does not invent fallback/demo data when the API is unavailable.
 *
 * Serve the portal behind a same-origin BFF/reverse proxy before enabling
 * these calls in a real environment.
 */
const API_BASE = "/api/v1";

export class PortalApiError extends Error {
  constructor(message, { status = 0, code = "network_error", cause } = {}) {
    super(message, { cause });
    this.name = "PortalApiError";
    this.status = status;
    this.code = code;
  }
}

async function request(path, { signal } = {}) {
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
  } catch (cause) {
    if (cause?.name === "AbortError") throw cause;
    throw new PortalApiError("Сервертэй холбогдож чадсангүй. Холболтоо шалгаад дахин оролдоно уу.", { code: "network_error", cause });
  }
  if (response.status === 401) throw new PortalApiError("Нэвтрэх хугацаа дууссан эсвэл нэвтрээгүй байна.", { status: 401, code: "unauthenticated" });
  if (response.status === 403) throw new PortalApiError("Танд энэ мэдээллийг харах эрх олгогдоогүй байна.", { status: 403, code: "forbidden" });
  if (response.status === 503) throw new PortalApiError("Нэвтрэлт эсвэл үйлчилгээний тохиргоо бэлэн болоогүй байна.", { status: 503, code: "not_ready" });
  if (!response.ok) throw new PortalApiError("Сервер хүсэлтийг боловсруулж чадсангүй. Дараа дахин оролдоно уу.", { status: response.status, code: "http_error" });
  try {
    return await response.json();
  } catch (cause) {
    throw new PortalApiError("Серверээс ирсэн өгөгдлийн формат буруу байна.", { status: response.status, code: "invalid_response", cause });
  }
}

export function getCurrentIdentity(options) {
  return request("/auth/me", options);
}

export function getDocumentDashboardSummary(options) {
  return request("/documents/dashboard/summary", options);
}

export function getDocumentDueItems({ days = 7, limit = 100, includeOverdue = true, signal } = {}) {
  const params = new URLSearchParams({ days: String(days), limit: String(limit), include_overdue: String(includeOverdue) });
  return request(`/documents/dashboard/due-items?${params.toString()}`, { signal });
}

export async function loadDocumentDashboard(options = {}) {
  const identity = await getCurrentIdentity(options);
  if (!Array.isArray(identity.scopes) || !identity.scopes.includes("documents:read")) {
    throw new PortalApiError("Баримт бичгийн мэдээлэл харах эрх олгогдоогүй байна.", { status: 403, code: "missing_scope" });
  }
  const [summary, dueItems] = await Promise.all([
    getDocumentDashboardSummary(options),
    getDocumentDueItems({ signal: options.signal }),
  ]);
  return { identity, summary, dueItems };
}
