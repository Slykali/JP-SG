import { useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/ui/Button";
import { Input } from "@/ui/Input";
import { useTranslation } from "@/hooks/useTranslation";
import { api } from "@/lib/api";
import { BetaBanner } from "@/components/BetaBanner";
import { useToast } from "@/ui/Toast";
import { ArrowLeft, Loader2, Copy, Check } from "lucide-react";

export function ForgotPassword() {
  const { t } = useTranslation();
  const { addToast } = useToast();
  const [emailOrUsername, setEmailOrUsername] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [resetLink, setResetLink] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    const value = emailOrUsername.trim();
    if (!value) {
      setError("Email or username required");
      return;
    }
    setLoading(true);
    try {
      const isEmail = value.includes("@");
      const res = await api<{ resetLink: string }>("/api/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify(isEmail ? { email: value } : { username: value }),
      });
      setResetLink(res.resetLink);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  };

  const copyLink = async () => {
    if (!resetLink) return;
    try {
      await navigator.clipboard.writeText(resetLink);
      setCopied(true);
      addToast({ title: t("resetLinkCopied"), type: "success" });
      setTimeout(() => setCopied(false), 2000);
    } catch {
      addToast({ title: "Copy failed", type: "error" });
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
            <h1 className="text-xl font-bold tracking-tight text-foreground mb-2">
              {t("forgotPasswordTitle")}
            </h1>
            <p className="text-subtitle text-muted-foreground mb-6">
              {t("forgotPasswordDesc")}
            </p>

            {!resetLink ? (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                    {t("email")} / {t("username")}
                  </label>
                  <Input
                    type="text"
                    placeholder={t("emailPlaceholder")}
                    value={emailOrUsername}
                    onChange={(e) => setEmailOrUsername(e.target.value)}
                    className="h-11"
                    autoComplete="username email"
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
            ) : (
              <div className="space-y-4">
                <p className="text-subtitle text-muted-foreground">
                  {t("resetLinkSent")}
                </p>
                <div className="flex gap-2">
                  <Input
                    readOnly
                    value={resetLink}
                    className="h-11 text-caption font-mono truncate"
                  />
                  <Button
                    type="button"
                    variant="outline"
                    size="icon"
                    className="shrink-0 h-11 w-11"
                    onClick={copyLink}
                  >
                    {copied ? (
                      <Check className="h-4 w-4 text-green-600" />
                    ) : (
                      <Copy className="h-4 w-4" />
                    )}
                  </Button>
                </div>
                <Link to="/login">
                  <Button variant="outline" className="w-full">
                    {t("back")} to {t("login")}
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
