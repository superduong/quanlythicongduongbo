import axios from "axios";

/** Browser: proxy qua Next.js /api → tránh lỗi CORS. Server/SSR: gọi thẳng gateway. */
export function getApiBaseUrl(): string {
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL;
  }
  if (typeof window !== "undefined") {
    return "/api";
  }
  return "http://127.0.0.1:8000";
}

export const api = axios.create({
  baseURL: getApiBaseUrl(),
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export async function login(email: string, password: string) {
  const { data } = await api.post("/auth/login", { email, password });
  if (!data?.data?.access_token) {
    throw new Error(data?.errors?.[0] || data?.detail || "Phản hồi đăng nhập không hợp lệ");
  }
  const tokens = data.data;
  localStorage.setItem("access_token", tokens.access_token);
  localStorage.setItem("refresh_token", tokens.refresh_token);
  return tokens;
}

export function getLoginErrorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) {
    return "Không kết nối được server. Chạy: ./scripts/start-chatbot.sh";
  }
  if (error.code === "ERR_NETWORK" || !error.response) {
    return "Không kết nối API. Mở Docker Desktop, chạy: ./scripts/start-chatbot.sh rồi restart frontend (npm run dev).";
  }
  if (error.response.status === 401) {
    return "Sai email hoặc mật khẩu.";
  }
  const detail = error.response.data?.detail;
  if (typeof detail === "string") return detail;
  return `Lỗi đăng nhập (${error.response.status})`;
}

export async function uploadBOQ(projectId: string, file: File) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await api.post(`/projects/${projectId}/boq/upload`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data.data;
}

export async function getBOQItems(projectId: string, page = 1, size = 100) {
  const { data } = await api.get(`/projects/${projectId}/boq/items`, {
    params: { page, size },
  });
  return data;
}

export interface ChartSpecResponse {
  chart_type: string;
  title: string;
  metric_id: string;
  echarts_option: Record<string, unknown>;
  rows?: Record<string, unknown>[];
  insight?: string | null;
}

export interface ChatAIResponse {
  session_id: string;
  message: string;
  agent_used?: string | null;
  chart?: ChartSpecResponse | null;
}

export async function chatAI(projectId: string, message: string): Promise<ChatAIResponse> {
  const { data } = await api.post("/ai/chat", {
    project_id: projectId,
    message,
  });
  return data.data;
}

export function getAuthErrorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) {
    return "Lỗi không xác định. Kiểm tra API Gateway đang chạy tại http://localhost:8000";
  }
  if (error.code === "ERR_NETWORK" || !error.response) {
    return "Không kết nối được backend. Chạy: docker compose up -d postgres redis auth-service ai-service api-gateway";
  }
  if (error.response.status === 401) {
    return "Chưa đăng nhập. Vào /login để lấy JWT token trước khi dùng AI.";
  }
  if (error.response.status === 502 || error.response.status === 503) {
    const detail = error.response.data?.detail;
    if (typeof detail === "string" && (detail.includes("quota") || detail.includes("429"))) {
      return "OpenAI hết quota. Chatbot sẽ dùng chế độ offline sau khi rebuild ai-service, hoặc đổi DEEPSEEK_API_KEY trong .env.";
    }
    return "AI service chưa sẵn sàng. Chạy: docker compose -f docker-compose.chatbot.yml logs ai-service";
  }
  const detail = error.response.data?.detail;
  return typeof detail === "string" ? detail : `Lỗi API (${error.response.status})`;
}
