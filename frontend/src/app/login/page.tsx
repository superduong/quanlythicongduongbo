"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import axios from "axios";
import { login, getLoginErrorMessage, getApiBaseUrl } from "@/lib/api";
import { brand } from "@/lib/brand";
import { Logo } from "@/components/brand/Logo";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("admin@rcpm.vn");
  const [password, setPassword] = useState("admin123456");
  const [error, setError] = useState("");
  const [backendOk, setBackendOk] = useState<boolean | null>(null);

  useEffect(() => {
    axios
      .get(`${getApiBaseUrl()}/health`, { timeout: 5000 })
      .then(() => setBackendOk(true))
      .catch(() => setBackendOk(false));
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(email, password);
      router.push("/dashboard");
    } catch (err) {
      setError(getLoginErrorMessage(err));
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-base-bg px-4">
      <form
        onSubmit={handleSubmit}
        className="bg-base-surface rounded-xl p-8 w-full max-w-md shadow-card border border-base-border"
      >
        <div className="mb-8 text-center">
          <Logo variant="login" />
          <p className="text-sm text-base-muted mt-4">{brand.tagline}</p>
          <p className="text-xs mt-1" style={{ color: brand.gold }}>
            {brand.slogan}
          </p>
        </div>
        {backendOk === false && (
          <p className="text-amber-800 text-sm mb-4 bg-amber-50 border border-amber-200 p-3 rounded">
            Backend chưa chạy. Terminal: <code className="text-xs">./scripts/start-chatbot.sh</code>
            <br />
            Sau đó restart: <code className="text-xs">cd frontend && npm run dev</code>
          </p>
        )}
        {backendOk === true && (
          <p className="text-green-700 text-xs mb-4 bg-green-50 p-2 rounded">✓ Đã kết nối API</p>
        )}
        {error && <p className="text-red-600 text-sm mb-4 bg-red-50 p-2 rounded">{error}</p>}
        <label className="block text-xs font-medium text-base-muted uppercase mb-1">Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full border border-base-border rounded-lg px-4 py-2.5 mb-4 text-sm"
        />
        <label className="block text-xs font-medium text-base-muted uppercase mb-1">Mật khẩu</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full border border-base-border rounded-lg px-4 py-2.5 mb-6 text-sm"
        />
        <button type="submit" className="w-full btn-primary justify-center py-3">
          Đăng nhập
        </button>
        <p className="text-center text-xs text-base-muted mt-4">{brand.companyName}</p>
      </form>
    </div>
  );
}
