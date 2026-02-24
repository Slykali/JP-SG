import { useState, useEffect } from "react";
import { Link, useSearchParams, useNavigate } from "react-router-dom";
import { Button } from "@/ui/Button";
import { Input } from "@/ui/Input";
import { useTranslation } from "@/hooks/useTranslation";
import { api } from "@/lib/api";
import { BetaBanner } from "@/components/BetaBanner";
import { useToast } from "@/ui/Toast";
import { ArrowLeft, Lock, Loader2 } from "lucide-react";

export function ResetPassword() {
  const { t } = useTranslation();
  const { addToast } = useToast();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get("token") ?? "";
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (!token) setError("Missing reset token");
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (newPassword.length < 6) {
      setError("Password must be at least 6 characters");
      return;
    }
    if (newPassword !== confirmPassword) {
      setError(t("passwordsDontMatch"));
      return;
    }
    setLoading(true);
    try {
      await api("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, newPassword }),
      });
      setSuccess(true);
      addToast({ title: t("passwordChanged"), type: "success" });
      setTimeout(() => navigate("/login", { replace: true }), 2000);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-muted/50 to-background dark:from-muted/20 dark:to-background overflow-y-auto">
      <BetaBanner />
      <div className="flex flex-col items-center px-4 sm:px-6 py-12 sm:py-20 pb-24">
        <div className="w-full max-w-[24rem]">
          <Link
            to="/login"
            className="inline-flex items-center gap-2 text-caption text-muted-foreground hover:text-foreground mb-6"
          >
            <ArrowLeft className="h-4 w-4" />
            {t("back")}
          </Link>
          <div className="rounded-3xl border border-border/50 bg-card/80 dark:bg-card/90 shadow-xl shadow-black/5 dark:shadow-none backdrop-blur-sm p-8 sm:p-10">
            <div className="flex items-center gap-3 mb-4">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary/10">
                <Lock className="h-5 w-5 text-primary" />
              </div>
              <div>
                <h1 className="text-xl font-bold tracking-tight text-foreground">
                  {t("resetPasswordTitle")}
                </h1>
                <p className="text-caption text-muted-foreground">
                  {t("resetPasswordDesc")}
                </p>
              </div>
            </div>

            {!token ? (
              <p className="text-sm text-red-500 bg-red-500/10 rounded-lg px-3 py-2">
                {error}
              </p>
            ) : success ? (
              <p className="text-subtitle text-muted-foreground">
                {t("passwordChanged")}. Redirecting to login…
              </p>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                    {t("newPassword")}
                  </label>
                  <Input
                    type="password"
                    placeholder="••••••••"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    className="h-11"
                    minLength={6}
                    autoComplete="new-password"
                  />
                </div>
                <div>
                  <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                    {t("confirmPassword")}
                  </label>
                  <Input
                    type="password"
                    placeholder="••••••••"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    className="h-11"
                    minLength={6}
                    autoComplete="new-password"
                  />
                </div>
                {error && (
                  <p className="text-sm text-red-500 bg-red-500/10 dark:bg-red-500/20 rounded-lg px-3 py-2">
                    {error}
                  </p>
                )}
                <Button type="submit" className="w-full h-11" disabled={loading}>
                  {loading ? (
                    <Loader2 className="h-5 w-5 animate-spin mx-auto" />
                  ) : (
                    t("resetPassword")
                  )}
                </Button>
              </form>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
