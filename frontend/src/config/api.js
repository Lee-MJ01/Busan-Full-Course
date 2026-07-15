const apiOrigin =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, "");

if (!apiOrigin) {
  throw new Error("VITE_API_BASE_URL이 설정되지 않았습니다.");
}

export const API_BASE_URL = `${apiOrigin}/api`;