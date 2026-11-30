import { apiRequest, setAuthToken } from "@/src/lib/api"
import { alerts, auditEvents, cases, customers, detections, geoData, riskData, severityData, transactions, volumeSeries } from "@/src/data/mock-data"
import type { Alert, AuditEvent, CaseRecord, Customer, Detection, Transaction } from "@/src/types"

export const authService = {
  login: async (username: string, password: string) => {
    const res = await apiRequest<{ access_token: string; token_type: string; user: { id: number; email: string; full_name: string; role: string } }>(
      "/auth/login",
      { method: "POST", body: JSON.stringify({ username, password }) }
    )
    if (res?.access_token) {
      setAuthToken(res.access_token)
    }
    return res
  },
  register: async (email: string, password: string, fullName: string, role = "AML Analyst") => {
    const res = await apiRequest<{ access_token: string; token_type: string; user: { id: number; email: string; full_name: string; role: string } }>(
      "/auth/register",
      { method: "POST", body: JSON.stringify({ email, password, full_name: fullName, role }) }
    )
    if (res?.access_token) {
      setAuthToken(res.access_token)
    }
    return res
  },
  me: () => apiRequest<{ id: number; email: string; full_name: string; role: string }>("/auth/me").catch(() => null),
  logout: () => setAuthToken(null),
}

export const transactionService = {
  list: (params?: { search?: string; country?: string; risk?: string; min_amount?: number; max_amount?: number }) => {
    const query = new URLSearchParams()
    if (params?.search) query.set("search", params.search)
    if (params?.country && params.country !== "All countries") query.set("country", params.country)
    if (params?.risk && params.risk !== "All risk levels") query.set("risk", params.risk)
    if (params?.min_amount) query.set("min_amount", String(params.min_amount))
    if (params?.max_amount) query.set("max_amount", String(params.max_amount))
    const qs = query.toString() ? `?${query.toString()}` : ""
    return apiRequest<Transaction[]>(`/transactions${qs}`).catch(() => transactions)
  },
  get: (id: string) => apiRequest<Transaction>(`/transactions/${encodeURIComponent(id)}`).catch(() => transactions.find((item) => item.id === id)),
  create: (data: Partial<Transaction>) => apiRequest<Transaction>("/transactions", { method: "POST", body: JSON.stringify(data) }),
  importCsv: (content: string) => apiRequest<{ imported_count: number; failed_count: number; alerts_generated: number; errors: string[] }>(
    "/transactions/import",
    { method: "POST", body: content, headers: { "Content-Type": "text/csv" } }
  ),
}

export const alertService = {
  list: (params?: { severity?: string; status?: string; analyst?: string; search?: string }) => {
    const query = new URLSearchParams()
    if (params?.severity && params.severity !== "All priorities") query.set("severity", params.severity)
    if (params?.status && params.status !== "All statuses") query.set("status", params.status)
    if (params?.analyst && params.analyst !== "All analysts") query.set("analyst", params.analyst)
    if (params?.search) query.set("search", params.search)
    const qs = query.toString() ? `?${query.toString()}` : ""
    return apiRequest<Alert[]>(`/alerts${qs}`).catch(() => alerts)
  },
  get: (id: string) => apiRequest<Alert>(`/alerts/${encodeURIComponent(id)}`).catch(() => alerts.find((item) => item.id === id)),
  update: (id: string, patch: Partial<Alert>) => apiRequest<Alert>(`/alerts/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify(patch) }),
  addNote: (id: string, note: string) => apiRequest(`/alerts/${encodeURIComponent(id)}/notes`, { method: "POST", body: JSON.stringify({ note }) }),
}

export const customerService = {
  list: (params?: { search?: string; category?: string; status?: string }) => {
    const query = new URLSearchParams()
    if (params?.search) query.set("search", params.search)
    if (params?.category && params.category !== "All categories") query.set("category", params.category)
    if (params?.status && params.status !== "All statuses") query.set("status", params.status)
    const qs = query.toString() ? `?${query.toString()}` : ""
    return apiRequest<Customer[]>(`/customers${qs}`).catch(() => customers)
  },
  get: (id: string) => apiRequest<Customer>(`/customers/${encodeURIComponent(id)}`).catch(() => customers.find((item) => item.id === id)),
  create: (data: { name: string; accountType?: string; country?: string }) => apiRequest<Customer>("/customers", { method: "POST", body: JSON.stringify(data) }),
}

export const detectionService = {
  list: () => apiRequest<Detection[]>("/detections").catch(() => detections),
  rules: () => apiRequest<unknown[]>("/detection/rules").catch(() => []),
  run: () => apiRequest("/monitoring/run", { method: "POST" }),
}

export const riskService = {
  distribution: () => apiRequest<typeof riskData>("/risk/distribution").catch(() => riskData),
  overview: () => apiRequest("/risk/overview").catch(() => null),
}

export const investigationService = {
  list: () => apiRequest<CaseRecord[]>("/investigations").catch(() => cases),
  askAssistant: (prompt: string, context?: Record<string, string>) =>
    apiRequest<{ prompt: string; response: string; disclaimer: string; provider: string }>(
      "/investigations/assistant",
      { method: "POST", body: JSON.stringify({ prompt, context }) }
    ),
}

export const caseService = {
  list: (params?: { search?: string; priority?: string; status?: string }) => {
    const query = new URLSearchParams()
    if (params?.search) query.set("search", params.search)
    if (params?.priority && params.priority !== "All priorities") query.set("priority", params.priority)
    if (params?.status && params.status !== "All statuses") query.set("status", params.status)
    const qs = query.toString() ? `?${query.toString()}` : ""
    return apiRequest<CaseRecord[]>(`/cases${qs}`).catch(() => cases)
  },
  get: (id: string) => apiRequest<CaseRecord>(`/cases/${encodeURIComponent(id)}`).catch(() => cases.find((item) => item.id === id)),
  create: (record: { title: string; customer: string; priority: string; analyst: string; category?: string; note?: string }) =>
    apiRequest<CaseRecord>("/cases", { method: "POST", body: JSON.stringify(record) }),
  update: (id: string, patch: Partial<CaseRecord>) => apiRequest<CaseRecord>(`/cases/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify(patch) }),
  addNote: (id: string, note: string) => apiRequest(`/cases/${encodeURIComponent(id)}/notes`, { method: "POST", body: JSON.stringify({ note }) }),
  getNotes: (id: string) => apiRequest<string[]>(`/cases/${encodeURIComponent(id)}/notes`).catch(() => []),
  getAllNotes: () => apiRequest<Record<string, string[]>>("/cases/notes/all").catch(() => ({})),
}

export const screeningService = {
  search: (query: string, type?: string, country?: string) => {
    const params = new URLSearchParams()
    if (query) params.set("query", query)
    if (type && type !== "Any type") params.set("type", type)
    if (country && country !== "Any country") params.set("country", country)
    const qs = params.toString() ? `?${params.toString()}` : ""
    return apiRequest<Array<{ name: string; kind: string; country: string; score: number; source: string; status: string; customer: string }>>(`/screening${qs}`)
  },
}

export const reportService = {
  summary: () => apiRequest("/reports/summary"),
  exportRows: () => transactions,
}

export const analyticsService = {
  overview: () => apiRequest<{ total_transactions: string; transactions_monitored: string; suspicious_activity: string; active_alerts: string; open_investigations: string; high_risk_customers: string }>("/analytics/overview"),
  volume: () => apiRequest<typeof volumeSeries>("/analytics/volume").catch(() => volumeSeries),
  severity: () => apiRequest<typeof severityData>("/analytics/severity").catch(() => severityData),
  geography: () => apiRequest<typeof geoData>("/analytics/geography").catch(() => geoData),
}

export const auditService = {
  list: (search?: string, action?: string) => {
    const params = new URLSearchParams()
    if (search) params.set("search", search)
    if (action && action !== "All actions") params.set("action", action)
    const qs = params.toString() ? `?${params.toString()}` : ""
    return apiRequest<AuditEvent[]>(`/audit-logs${qs}`).catch(() => auditEvents)
  },
  log: (entry: { action: string; resource: string; description: string; analyst?: string }) =>
    apiRequest<AuditEvent>("/audit-logs", { method: "POST", body: JSON.stringify(entry) }),
}
