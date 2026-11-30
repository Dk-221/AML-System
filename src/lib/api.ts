const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api/v1").replace(/\/$/, "")

export class ApiError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message)
    this.name = "ApiError"
  }
}

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null
  return localStorage.getItem("aml_auth_token")
}

export function setAuthToken(token: string | null) {
  if (typeof window === "undefined") return
  if (token) {
    localStorage.setItem("aml_auth_token", token)
  } else {
    localStorage.removeItem("aml_auth_token")
  }
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getAuthToken()
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init?.headers as Record<string, string>),
  }

  if (token && !headers["Authorization"]) {
    headers["Authorization"] = `Bearer ${token}`
  }

  const url = `${API_URL}${path.startsWith("/") ? path : `/${path}`}`

  try {
    const response = await fetch(url, {
      ...init,
      headers,
    })

    if (response.status === 401) {
      if (typeof window !== "undefined") {
        window.dispatchEvent(new CustomEvent("aml:unauthorized"))
      }
      throw new ApiError("Session expired or unauthorized. Please sign in.", 401)
    }

    if (!response.ok) {
      let errorMsg = `API request failed (${response.status})`
      try {
        const errorJson = await response.json()
        if (errorJson.detail) {
          errorMsg = typeof errorJson.detail === "string" ? errorJson.detail : JSON.stringify(errorJson.detail)
        }
      } catch {
        // use default error message
      }
      throw new ApiError(errorMsg, response.status)
    }

    // Check if response has content
    const contentType = response.headers.get("content-type") || ""
    if (contentType.includes("application/json")) {
      return (await response.json()) as T
    }
    return (await response.text()) as unknown as T
  } catch (err: unknown) {
    if (err instanceof ApiError) throw err
    throw new ApiError((err as Error).message || "Network error. Backend service may be unreachable.")
  }
}
