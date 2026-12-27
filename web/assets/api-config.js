/**
 * OT UNION single API origin contract.
 * Browser modules may call only a same-origin BFF path; never a remote API host.
 * An empty setting intentionally disables live requests until the BFF is deployed.
 */
const metaValue = document.querySelector('meta[name="ot-union-api-base"]')?.content?.trim() || "";
const candidate = window.OT_UNION_CONFIG?.apiBase?.trim() || metaValue;
const isSafePath = candidate.startsWith("/") && !candidate.startsWith("//") && !candidate.includes("\\");
export const API_BASE = isSafePath ? candidate.replace(/\/$/, "") : "";
