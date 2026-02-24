import { useState, useEffect } from "react";
import { useNavigate, useSearchParams, Link } from "react-router-dom";
import { Camera, Lock, Mail, Loader2 } from "lucide-react";
import { useSettings } from "@/hooks/useSettings";
import { Button } from "@/ui/Button";
import { Input } from "@/ui/Input";
import { useAuth } from "@/hooks/useAuth";
import { useTranslation } from "@/hooks/useTranslation";
import { cn } from "@/lib/utils";
import { BetaBanner } from "@/components/BetaBanner";
import { SocialFooter } from "@/components/SocialFooter";
import logoSrc from "@/assets/logo.png";

type Mode = "login" | "register";

export function Login() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { login, register } = useAuth();
  const { t } = useTranslation();
  const { language, setSettings } = useSettings();
  const [mode, setMode] = useState<Mode>("login");
  const [loading, setLoading] = useState(false);
  const [postAuthLoading, setPostAuthLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const m = searchParams.get("mode");
    if (m === "register") setMode("register");
  }, [searchParams]);

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email, setEmail] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [cameraSpec, setCameraSpec] = useState("");
  const [instagramUsername, setInstagramUsername] = useState("");
  const [twitterUsername, setTwitterUsername] = useState("");
  const [bio, setBio] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "login") {
        if (!username.trim() || !password) {
          setError(t("loginRequired"));
          return;
        }
        await login({ username: username.trim(), password });
      } else {
        if (!username.trim() || !password || !firstName.trim() || !lastName.trim()) {
          setError(t("allFieldsRequired"));
          return;
        }
        await register({
          username: username.trim(),
          password,
          email: email.trim() || undefined,
          firstName: firstName.trim(),
          lastName: lastName.trim(),
          cameraModel: cameraSpec.trim() || undefined,
          bio: bio.trim() || undefined,
          instagramUsername: instagramUsername.trim() || undefined,
          twitterUsername: twitterUsername.trim() || undefined,
        });
      }
      setLoading(false);
      setPostAuthLoading(true);
      const delayMs = 1000 + Math.random() * 4000;
      setTimeout(() => {
        setPostAuthLoading(false);
        navigate("/", { replace: true });
      }, delayMs);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  };

  if (postAuthLoading) {
    return (
      <div className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 bg-background/95 backdrop-blur-sm">
        <Loader2 className="h-10 w-10 animate-spin text-primary" aria-hidden />
        <p className="text-subtitle text-muted-foreground">{t("pleaseWait")}</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-muted/50 to-background dark:from-muted/20 dark:to-background overflow-y-auto">
      <BetaBanner />
      <div className="flex flex-col items-center px-4 sm:px-6 py-12 sm:py-20 pb-24">
        <div className="w-full max-w-[24rem]">
          <div className="rounded-3xl border border-border/50 bg-card/80 dark:bg-card/90 shadow-xl shadow-black/5 dark:shadow-none backdrop-blur-sm p-8 sm:p-10">
            <div className="text-center mb-8">
              <div className="flex items-center justify-end gap-2 mb-4">
                <span className="text-caption text-muted-foreground">{t("chooseLanguage")}</span>
                {(["en", "tr"] as const).map((lang) => (
                  <button
                    key={lang}
                    type="button"
                    onClick={() => setSettings({ language: lang })}
                    className={cn(
                      "text-caption font-medium px-3 py-1.5 rounded-lg transition-colors",
                      language === lang
                        ? "bg-primary text-primary-foreground"
                        : "text-muted-foreground hover:text-foreground hover:bg-muted"
                    )}
                  >
                    {lang === "en" ? "EN" : "TR"}
                  </button>
                ))}
              </div>
              <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-primary/10 dark:bg-primary/15 mb-4 overflow-hidden ring-2 ring-primary/20">
                {/* #region agent log */}
                <img
                  src={logoSrc}
                  alt={t("appName")}
                  className="w-16 h-16 object-contain"
                  onLoad={() => { fetch('http://127.0.0.1:7275/ingest/79ac455b-20d2-4a5a-bb6a-86719c2405ee',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'81ba77'},body:JSON.stringify({sessionId:'81ba77',location:'Login.tsx:logo',message:'Login logo loaded',data:{src:logoSrc,ok:true},timestamp:Date.now(),hypothesisId:'H2',runId:'post-fix'})}).catch(()=>{}); }}
                  onError={() => { fetch('http://127.0.0.1:7275/ingest/79ac455b-20d2-4a5a-bb6a-86719c2405ee',{method:'POST',headers:{'Content-Type':'application/json','X-Debug-Session-Id':'81ba77'},body:JSON.stringify({sessionId:'81ba77',location:'Login.tsx:logo',message:'Login logo failed',data:{src:logoSrc,ok:false},timestamp:Date.now(),hypothesisId:'H2',runId:'post-fix'})}).catch(()=>{}); }}
                />
                {/* #endregion */}
              </div>
              <h1 className="text-xl font-bold tracking-tight text-foreground">
                {t("appName")}
              </h1>
              <p className="text-sm text-muted-foreground mt-1">
                {t("appSlogan")}
              </p>
            </div>

            <div className="flex rounded-xl bg-muted/70 dark:bg-muted/50 p-1 mb-6">
          <button
            type="button"
            onClick={() => { setMode("login"); setError(""); }}
            className={cn(
              "flex-1 py-2.5 rounded-xl text-caption font-medium transition-colors",
              mode === "login"
                ? "bg-background text-foreground shadow-sm"
                : "text-muted-foreground hover:text-foreground"
            )}
          >
            {t("login")}
          </button>
          <button
            type="button"
            onClick={() => { setMode("register"); setError(""); }}
            className={cn(
              "flex-1 py-2.5 rounded-xl text-caption font-medium transition-colors",
              mode === "register"
                ? "bg-background text-foreground shadow-sm"
                : "text-muted-foreground hover:text-foreground"
            )}
          >
            {t("register")}
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === "register" && (
            <>
              <p className="text-caption font-medium text-muted-foreground">{t("profileOptional")}</p>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                    {t("firstName")}
                  </label>
                  <Input
                    placeholder={t("firstName")}
                    value={firstName}
                    onChange={(e) => setFirstName(e.target.value)}
                    autoComplete="given-name"
                    className="h-11"
                  />
                </div>
                <div>
                  <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                    {t("lastName")}
                  </label>
                  <Input
                    placeholder={t("lastName")}
                    value={lastName}
                    onChange={(e) => setLastName(e.target.value)}
                    autoComplete="family-name"
                    className="h-11"
                  />
                </div>
              </div>
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("email")}
                </label>
                <Input
                  type="email"
                  placeholder={t("emailPlaceholder")}
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  autoComplete="email"
                  className="h-11"
                />
              </div>
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("cameraModel")}
                </label>
                <div className="relative">
                  <Camera className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                  <Input
                    placeholder={t("cameraModelPlaceholder")}
                    value={cameraSpec}
                    onChange={(e) => setCameraSpec(e.target.value)}
                    className="h-11 pl-10"
                  />
                </div>
              </div>
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("socialMedia")}
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <Input
                    placeholder={t("instagramUsernamePlaceholder")}
                    value={instagramUsername}
                    onChange={(e) => setInstagramUsername(e.target.value)}
                    className="h-11"
                    aria-label={t("instagramUsername")}
                  />
                  <Input
                    placeholder={t("twitterUsernamePlaceholder")}
                    value={twitterUsername}
                    onChange={(e) => setTwitterUsername(e.target.value)}
                    className="h-11"
                    aria-label={t("twitterUsername")}
                  />
                </div>
                <p className="text-caption text-muted-foreground mt-1">
                  {t("instagramUsername")} / {t("twitterUsername")}
                </p>
              </div>
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("bio")}
                </label>
                <textarea
                  placeholder={t("bioPlaceholder")}
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  rows={3}
                  className="w-full rounded-xl border border-input bg-background px-3 py-2.5 text-body text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
            </>
          )}

          <div>
            <label className="block text-caption font-medium text-muted-foreground mb-1.5">
              {t("username")}
            </label>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder={mode === "login" ? "username" : "username"}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                autoComplete="username"
                type="text"
                className="h-11 pl-10"
              />
            </div>
          </div>

          <div>
            <label className="block text-caption font-medium text-muted-foreground mb-1.5">
              {t("password")}
            </label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                type="password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete={mode === "login" ? "current-password" : "new-password"}
                className="h-11 pl-10"
              />
            </div>
            {mode === "login" && (
              <div className="text-right mt-1">
                <Link to="/forgot-password" className="text-caption text-primary hover:underline">
                  {t("forgotPassword")}
                </Link>
              </div>
            )}
          </div>

          {error && (
            <p className="text-sm text-red-500 bg-red-500/10 dark:bg-red-500/20 rounded-lg px-3 py-2">{error}</p>
          )}

          <Button
            type="submit"
            className="w-full h-11 rounded-xl font-medium"
            disabled={loading}
          >
            {loading ? t("pleaseWait") : mode === "login" ? t("login") : t("createAccount")}
          </Button>
        </form>

            <p className="text-center text-sm text-muted-foreground mt-5">
              {mode === "login"
                ? t("noAccount")
                : t("haveAccount")}{" "}
              <button
                type="button"
                onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}
                className="text-primary hover:underline font-medium"
              >
                {mode === "login" ? t("register") : t("login")}
              </button>
            </p>
          </div>
        </div>
        <div className="w-full max-w-[24rem] mt-8 pt-6 border-t border-border/40 text-center">
          <SocialFooter />
        </div>
      </div>
    </div>
  );
}
