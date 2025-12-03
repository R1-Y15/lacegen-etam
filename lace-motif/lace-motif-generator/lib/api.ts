export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"

export const apiUrl = (path: string) => {
  if (!path) return API_BASE_URL
  if (path.startsWith("http")) {
    return path
  }
  if (!path.startsWith("/")) {
    return `${API_BASE_URL}/${path}`
  }
  return `${API_BASE_URL}${path}`
}

