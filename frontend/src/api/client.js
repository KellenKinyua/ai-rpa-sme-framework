const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: options.body instanceof FormData ? undefined : { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // response had no JSON body
    }
    throw new Error(detail);
  }
  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  getDashboard: () => request("/api/dashboard"),
  listDocuments: () => request("/api/documents"),
  getDocument: (id) => request(`/api/documents/${id}`),
  uploadDocument: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/api/documents", { method: "POST", body: form });
  },
  listReconciliation: () => request("/api/reconciliation"),
  resolveReconciliation: (documentId, body) =>
    request(`/api/reconciliation/${documentId}/resolve`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listKyc: () => request("/api/kyc"),
  resolveKyc: (documentId, body) =>
    request(`/api/kyc/${documentId}/resolve`, {
      method: "POST",
      body: JSON.stringify(body),
    }),
  listAuditLog: () => request("/api/audit"),
  listMerchants: () => request("/api/merchants"),
};

export { BASE_URL };
