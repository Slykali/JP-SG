import {
  Moon,
  Sun,
  Monitor,
  User,
  Type,
  Layout,
  Palette,
  PanelLeftClose,
  MonitorPlay,
  Zap,
  LayoutGrid,
  Upload,
  Search,
  CheckSquare,
  Settings as SettingsIcon,
  Shield,
  ChevronUp,
  ChevronDown,
  Lock,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useState, useEffect } from "react";
import { PageContainer } from "@/layout/PageContainer";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/ui/Card";
import { Button } from "@/ui/Button";
import { Input } from "@/ui/Input";
import { useTheme } from "@/hooks/useTheme";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/ui/Toast";
import { useSettings, type FontSize, type Density, type AccentColor, type Language } from "@/hooks/useSettings";
import { useTranslation } from "@/hooks/useTranslation";
import { cn } from "@/lib/utils";
import type { TranslationKey } from "@/lib/i18n";

const DOCK_LABEL_KEYS: Record<string, TranslationKey> = {
  "/": "navGallery",
  "/upload": "navUpload",
  "/search": "navSearch",
  "/moderation": "navModeration",
  "/admin": "navAdmin",
  "/settings": "navSettings",
};
const DOCK_ICONS: Record<string, LucideIcon> = {
  "/": LayoutGrid,
  "/upload": Upload,
  "/search": Search,
  "/moderation": CheckSquare,
  "/admin": Shield,
  "/settings": SettingsIcon,
};

export function Settings() {
  const { theme, setTheme } = useTheme();
  const settings = useSettings();
  const { t } = useTranslation();
  const { user, logout, updateProfile, changePassword } = useAuth();
  const { addToast } = useToast();
  const [displayName, setDisplayName] = useState("");
  const [cameraModel, setCameraModel] = useState("");
  const [instagramUsername, setInstagramUsername] = useState("");
  const [twitterUsername, setTwitterUsername] = useState("");
  const [bio, setBio] = useState("");
  const [profileSaving, setProfileSaving] = useState(false);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [passwordSaving, setPasswordSaving] = useState(false);

  useEffect(() => {
    if (user) {
      setDisplayName(user.displayName ?? "");
      setCameraModel(user.cameraModel ?? "");
      setInstagramUsername(user.instagramUsername ?? "");
      setTwitterUsername(user.twitterUsername ?? "");
      setBio(user.bio ?? "");
    }
  }, [user]);

  const handleSaveProfile = async () => {
    if (!user) return;
    setProfileSaving(true);
    try {
      await updateProfile({
        displayName: displayName.trim() || null,
        cameraModel: cameraModel.trim() || null,
        instagramUsername: instagramUsername.trim() || null,
        twitterUsername: twitterUsername.trim() || null,
        bio: bio.trim() || null,
      });
      addToast({ title: t("profileUpdated"), type: "success" });
    } catch (e) {
      addToast({ title: "Error", description: String(e), type: "error" });
    } finally {
      setProfileSaving(false);
    }
  };

  const handleChangePassword = async () => {
    if (!user) return;
    if (newPassword !== confirmPassword) {
      addToast({ title: t("passwordsDontMatch"), type: "error" });
      return;
    }
    if (newPassword.length < 6) {
      addToast({ title: "Password must be at least 6 characters", type: "error" });
      return;
    }
    setPasswordSaving(true);
    try {
      await changePassword(currentPassword, newPassword);
      addToast({ title: t("passwordChanged"), type: "success" });
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (e) {
      addToast({ title: "Error", description: String(e), type: "error" });
    } finally {
      setPasswordSaving(false);
    }
  };

  return (
    <PageContainer maxWidth="md">
      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <User className="h-4 w-4" />
            {t("profile")}
          </CardTitle>
          <CardDescription>
            {t("profileDesc")}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div>
              <p className="text-body">
                {t("loggedInAs")} <strong>{user?.username}</strong>
                {user?.displayName && (
                  <span className="text-muted-foreground"> ({user.displayName})</span>
                )}
              </p>
            </div>
            <Button variant="outline" onClick={logout}>
              {t("logout")}
            </Button>
          </div>
          <div className="border-t border-border pt-6 space-y-4">
            <h3 className="text-caption font-medium text-muted-foreground">{t("editProfile")}</h3>
            <div>
              <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                {t("displayName")}
              </label>
              <Input
                placeholder={t("displayName")}
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="h-11"
              />
            </div>
            <div>
              <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                {t("cameraModel")}
              </label>
              <Input
                placeholder={t("cameraModelPlaceholder")}
                value={cameraModel}
                onChange={(e) => setCameraModel(e.target.value)}
                className="h-11"
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("instagramUsername")}
                </label>
                <Input
                  placeholder={t("instagramUsernamePlaceholder")}
                  value={instagramUsername}
                  onChange={(e) => setInstagramUsername(e.target.value)}
                  className="h-11"
                />
              </div>
              <div>
                <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                  {t("twitterUsername")}
                </label>
                <Input
                  placeholder={t("twitterUsernamePlaceholder")}
                  value={twitterUsername}
                  onChange={(e) => setTwitterUsername(e.target.value)}
                  className="h-11"
                />
              </div>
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
            <Button onClick={handleSaveProfile} disabled={profileSaving}>
              {profileSaving ? t("pleaseWait") : t("saveProfile")}
            </Button>
          </div>
          <div className="border-t border-border pt-6 space-y-4">
            <h3 className="text-caption font-medium text-muted-foreground flex items-center gap-2">
              <Lock className="h-4 w-4" />
              {t("changePassword")}
            </h3>
            <div>
              <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                {t("currentPassword")}
              </label>
              <Input
                type="password"
                placeholder={t("currentPassword")}
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                className="h-11"
              />
            </div>
            <div>
              <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                {t("newPassword")}
              </label>
              <Input
                type="password"
                placeholder={t("newPassword")}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="h-11"
              />
            </div>
            <div>
              <label className="block text-caption font-medium text-muted-foreground mb-1.5">
                {t("confirmPassword")}
              </label>
              <Input
                type="password"
                placeholder={t("confirmPassword")}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="h-11"
              />
            </div>
            <Button onClick={handleChangePassword} disabled={passwordSaving}>
              {passwordSaving ? t("pleaseWait") : t("changePassword")}
            </Button>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>{t("appearance")}</CardTitle>
          <CardDescription>
            {t("appearanceDesc")}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            {(
              [
                { value: "light" as const, icon: Sun, labelKey: "light" as const },
                { value: "dark" as const, icon: Moon, labelKey: "dark" as const },
                { value: "system" as const, icon: Monitor, labelKey: "system" as const },
              ] as const
            ).map(({ value, icon: Icon, labelKey }) => (
              <button
                key={value}
                onClick={() => setTheme(value)}
                className={cn(
                  "flex items-center gap-2 rounded-xl px-4 py-2.5 text-body transition-colors",
                  "hover:bg-accent",
                  theme === value && "bg-accent"
                )}
              >
                <Icon className="h-4 w-4" />
                {t(labelKey)}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Type className="h-4 w-4" />
            {t("language")}
          </CardTitle>
          <CardDescription>{t("languageDesc")}</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            {(["en", "tr"] as Language[]).map((value) => (
              <button
                key={value}
                onClick={() => settings.setSettings({ language: value })}
                className={cn(
                  "flex items-center gap-2 rounded-xl px-4 py-2.5 text-body transition-colors",
                  "hover:bg-accent",
                  settings.language === value && "bg-accent"
                )}
              >
                {value === "en" ? t("english") : t("turkish")}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Type className="h-4 w-4" />
            {t("fontSize")}
          </CardTitle>
          <CardDescription>{t("fontSizeDesc")}</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            {(["sm", "base", "lg"] as FontSize[]).map((value) => (
              <button
                key={value}
                onClick={() => settings.setSettings({ fontSize: value })}
                className={cn(
                  "flex items-center gap-2 rounded-xl px-4 py-2.5 text-body transition-colors capitalize",
                  "hover:bg-accent",
                  settings.fontSize === value && "bg-accent"
                )}
              >
                {value}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Layout className="h-4 w-4" />
            {t("density")}
          </CardTitle>
          <CardDescription>{t("densityDesc")}</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2 flex-wrap">
            {(
              [
                { value: "compact" as Density, labelKey: "compact" as const },
                { value: "comfortable" as Density, labelKey: "comfortable" as const },
                { value: "spacious" as Density, labelKey: "spacious" as const },
              ] as const
            ).map(({ value, labelKey }) => (
              <button
                key={value}
                onClick={() => settings.setSettings({ density: value })}
                className={cn(
                  "flex items-center gap-2 rounded-xl px-4 py-2.5 text-body transition-colors",
                  "hover:bg-accent",
                  settings.density === value && "bg-accent"
                )}
              >
                {t(labelKey)}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Palette className="h-4 w-4" />
            {t("accentColor")}
          </CardTitle>
          <CardDescription>{t("accentColorDesc")}</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2 flex-wrap">
            {(
              [
                { value: "blue" as AccentColor, class: "bg-blue-500" },
                { value: "green" as AccentColor, class: "bg-emerald-500" },
                { value: "purple" as AccentColor, class: "bg-purple-500" },
                { value: "orange" as AccentColor, class: "bg-orange-500" },
                { value: "rose" as AccentColor, class: "bg-rose-500" },
              ] as const
            ).map(({ value, class: colorClass }) => (
              <button
                key={value}
                onClick={() => settings.setSettings({ accentColor: value })}
                className={cn(
                  "w-10 h-10 rounded-xl transition-all ring-2 ring-transparent",
                  colorClass,
                  settings.accentColor === value && "ring-foreground ring-offset-2"
                )}
                aria-label={`Accent ${value}`}
              />
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <PanelLeftClose className="h-4 w-4" />
            {t("dock")}
          </CardTitle>
          <CardDescription>
            {t("dockDesc")}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.sidebarCollapsed}
              onChange={(e) =>
                settings.setSettings({ sidebarCollapsed: e.target.checked })
              }
              className="rounded border-border"
            />
            <span className="text-body">{t("collapsedByDefault")}</span>
          </label>
          <div className="space-y-2">
            <p className="text-caption text-muted-foreground">{t("orderAndVisibility")}</p>
            {settings.dockOrder.map((path, index) => {
              const Icon = DOCK_ICONS[path];
              const hidden = settings.dockHidden.includes(path);
              const moveUp = () => {
                if (index === 0) return;
                const next = [...settings.dockOrder];
                [next[index - 1], next[index]] = [next[index], next[index - 1]];
                settings.setSettings({ dockOrder: next });
              };
              const moveDown = () => {
                if (index === settings.dockOrder.length - 1) return;
                const next = [...settings.dockOrder];
                [next[index], next[index + 1]] = [next[index + 1], next[index]];
                settings.setSettings({ dockOrder: next });
              };
              const toggleVisible = () => {
                settings.setSettings({
                  dockHidden: hidden
                    ? settings.dockHidden.filter((p) => p !== path)
                    : [...settings.dockHidden, path],
                });
              };
              const labelKey = DOCK_LABEL_KEYS[path];
              return (
                <div
                  key={path}
                  className={cn(
                    "flex items-center gap-3 rounded-xl px-3 py-2 border border-border/50",
                    hidden && "opacity-60"
                  )}
                >
                  {Icon && <Icon className="h-4 w-4 shrink-0 text-muted-foreground" />}
                  <span className="flex-1 text-body font-medium">
                    {labelKey ? t(labelKey) : path}
                  </span>
                  <div className="flex items-center gap-1">
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      onClick={moveUp}
                      disabled={index === 0}
                      aria-label={t("moveUp")}
                    >
                      <ChevronUp className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      onClick={moveDown}
                      disabled={index === settings.dockOrder.length - 1}
                      aria-label={t("moveDown")}
                    >
                      <ChevronDown className="h-4 w-4" />
                    </Button>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={!hidden}
                        onChange={toggleVisible}
                        className="rounded border-border"
                      />
                      <span className="text-caption">{t("show")}</span>
                    </label>
                  </div>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <MonitorPlay className="h-4 w-4" />
            {t("screensaver")}
          </CardTitle>
          <CardDescription>
            {t("screensaverDesc")}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.screensaverEnabled}
              onChange={(e) =>
                settings.setSettings({ screensaverEnabled: e.target.checked })
              }
              className="rounded border-border"
            />
            <span className="text-body">{t("enableScreensaver")}</span>
          </label>
          <div className="flex items-center gap-3">
            <span className="text-body">{t("afterMinutes")}</span>
            <select
              value={settings.screensaverMinutes}
              onChange={(e) =>
                settings.setSettings({
                  screensaverMinutes: Number(e.target.value),
                })
              }
              className="rounded-xl border border-border bg-background px-3 py-2 text-body"
            >
              {[1, 2, 5, 10, 15, 30].map((n) => (
                <option key={n} value={n}>
                  {n} {n === 1 ? t("minute") : t("minutes")}
                </option>
              ))}
            </select>
            <span className="text-body">{t("ofInactivity")}</span>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Zap className="h-4 w-4" />
            {t("animations")}
          </CardTitle>
          <CardDescription>
            {t("animationsDesc")}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.animationsEnabled}
              onChange={(e) =>
                settings.setSettings({ animationsEnabled: e.target.checked })
              }
              className="rounded border-border"
            />
            <span className="text-body">{t("enableAnimations")}</span>
          </label>
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={settings.reducedMotion}
              onChange={(e) =>
                settings.setSettings({ reducedMotion: e.target.checked })
              }
              className="rounded border-border"
            />
            <span className="text-body">{t("reducedMotion")}</span>
          </label>
        </CardContent>
      </Card>
    </PageContainer>
  );
}
