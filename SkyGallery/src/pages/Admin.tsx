import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Users, Flag, MoreHorizontal, KeyRound, Download } from "lucide-react";
import { PageContainer } from "@/layout/PageContainer";
import { Card, CardHeader, CardTitle, CardContent } from "@/ui/Card";
import { Button } from "@/ui/Button";
import { Badge } from "@/ui/Badge";
import { Input } from "@/ui/Input";
import { Skeleton } from "@/ui/Skeleton";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/ui/DropdownMenu";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/ui/Dialog";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/ui/Tabs";
import { EmptyState } from "@/components/EmptyState";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import { useTranslation } from "@/hooks/useTranslation";
import { useToast } from "@/ui/Toast";

interface User {
  id: string;
  username: string;
  email?: string | null;
  displayName?: string | null;
  role: string;
  banned: boolean;
  cameraModel?: string | null;
  bio?: string | null;
  instagramUsername?: string | null;
  twitterUsername?: string | null;
}

interface Report {
  id: string;
  reason: string;
  status: string;
}

export function Admin() {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const { addToast } = useToast();
  const { user, isLoading } = useAuth();
  const queryClient = useQueryClient();
  const [screenerPassword, setScreenerPassword] = useState("");
  const [tempPassword, setTempPassword] = useState<string | null>(null);
  const [userDetailId, setUserDetailId] = useState<string | null>(null);
  const [newPassPassword, setNewPassPassword] = useState<string | null>(null);
  const [newPassType, setNewPassType] = useState<string>("");

  useEffect(() => {
    if (!isLoading && (!user || user.role !== "admin")) navigate("/", { replace: true });
  }, [user, isLoading, navigate]);

  const { data: users = [], isLoading: usersLoading } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => api<User[]>("/api/users"),
  });

  const { data: reports = [] } = useQuery({
    queryKey: ["admin-reports"],
    queryFn: () => api<Report[]>("/api/reports"),
  });

  const { data: userDetail } = useQuery({
    queryKey: ["admin-user", userDetailId],
    queryFn: () => api<User>(`/api/users/${userDetailId}`),
    enabled: !!userDetailId,
  });

  interface ScreenerPass {
    id: string;
    type: string;
    expiresAt: string | null;
    usedAt: string | null;
    createdAt: string;
    valid: boolean;
  }
  const { data: screenerPasses = [], refetch: refetchPasses } = useQuery({
    queryKey: ["admin-screener-passes"],
    queryFn: () => api<ScreenerPass[]>("/api/admin/screener-passes"),
  });

  const updateUser = useMutation({
    mutationFn: ({
      id,
      role,
      banned,
    }: {
      id: string;
      role?: string;
      banned?: boolean;
    }) =>
      api(`/api/users/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ role, banned }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      if (userDetailId) queryClient.invalidateQueries({ queryKey: ["admin-user", userDetailId] });
    },
  });

  const exportEmails = async () => {
    try {
      const data = await api<{ emails: { email: string; username: string; displayName: string | null }[] }>("/api/admin/export-emails");
      const csv = ["email,username,displayName", ...data.emails.map((e) => `"${e.email}","${e.username}","${(e.displayName || "").replace(/"/g, '""')}"`)].join("\n");
      const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "sky-gallery-users-emails.csv";
      a.click();
      URL.revokeObjectURL(url);
      addToast({ title: "Emails exported", type: "success" });
    } catch (e) {
      addToast({ title: "Export failed", description: String(e), type: "error" });
    }
  };

  const setScreenerPasswordMutation = useMutation({
    mutationFn: (password: string) =>
      api<{ ok: boolean }>("/api/admin/screener-password", {
        method: "PATCH",
        body: JSON.stringify({ password }),
      }),
    onSuccess: () => {
      setScreenerPassword("");
      addToast({ title: t("profileUpdated"), type: "success" });
    },
    onError: (e) => addToast({ title: "Error", description: String(e), type: "error" }),
  });

  const generateTempPasswordMutation = useMutation({
    mutationFn: () =>
      api<{ ok: boolean; temporaryPassword?: string }>("/api/admin/screener-password", {
        method: "PATCH",
        body: JSON.stringify({ generateTemporary: true }),
      }),
    onSuccess: (data) => {
      setTempPassword(data.temporaryPassword ?? null);
      if (data.temporaryPassword)
        addToast({ title: t("temporaryPasswordLabel"), type: "success" });
    },
    onError: (e) => addToast({ title: "Error", description: String(e), type: "error" }),
  });

  const createScreenerPassMutation = useMutation({
    mutationFn: (type: "one_time" | "7_day" | "unlimited") =>
      api<{ id: string; type: string; password: string; expiresAt: string | null; createdAt: string }>("/api/admin/screener-passes", {
        method: "POST",
        body: JSON.stringify({ type }),
      }),
    onSuccess: (data) => {
      setNewPassPassword(data.password);
      setNewPassType(data.type);
      refetchPasses();
      addToast({ title: "Screener pass created", type: "success" });
    },
    onError: (e) => addToast({ title: "Error", description: String(e), type: "error" }),
  });

  const copyTempPassword = () => {
    if (tempPassword) {
      navigator.clipboard.writeText(tempPassword);
      addToast({ title: t("copyToClipboard"), type: "success" });
    }
  };

  return (
    <PageContainer>
      <Tabs defaultValue="users">
        <TabsList>
          <TabsTrigger value="users">Users</TabsTrigger>
          <TabsTrigger value="screener">Screener</TabsTrigger>
          <TabsTrigger value="reports">Reports</TabsTrigger>
        </TabsList>

        <TabsContent value="users" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="h-4 w-4" />
                Users
              </CardTitle>
              <div className="flex gap-2 mt-2">
                <Button variant="outline" size="sm" onClick={exportEmails}>
                  <Download className="h-4 w-4 mr-1" />
                  Export emails
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              {usersLoading ? (
                <div className="space-y-2">
                  {Array.from({ length: 5 }).map((_, i) => (
                    <Skeleton key={i} className="h-12 w-full" />
                  ))}
                </div>
              ) : users.length === 0 ? (
                <EmptyState
                  icon={Users}
                  title="No users yet"
                  description="Users will appear here when they sign up."
                />
              ) : (
                <div className="rounded-2xl border border-border/50 overflow-hidden">
                  <table className="w-full text-body">
                    <thead>
                      <tr className="border-b border-border/50 bg-muted/50">
                        <th className="text-left p-4 font-medium">User</th>
                        <th className="text-left p-4 font-medium">Role</th>
                        <th className="text-left p-4 font-medium">Status</th>
                        <th className="w-12 p-4" />
                      </tr>
                    </thead>
                    <tbody>
                      {users.map((u: User) => (
                        <tr
                          key={u.id}
                          className="border-b border-border/50 last:border-0 hover:bg-muted/30"
                        >
                          <td className="p-4">{u.username}</td>
                          <td className="p-4">
                            <select
                              value={u.role}
                              onChange={(e) => updateUser.mutate({ id: u.id, role: e.target.value })}
                              className="rounded-lg border border-border bg-background px-2 py-1 text-body text-left"
                            >
                              <option value="admin">Admin</option>
                              <option value="mod">Screener</option>
                              <option value="user">User</option>
                            </select>
                          </td>
                          <td className="p-4">
                            {u.banned ? (
                              <Badge variant="destructive">Banned</Badge>
                            ) : (
                              <Badge variant="success">Active</Badge>
                            )}
                          </td>
                          <td className="p-2">
                            <DropdownMenu>
                              <DropdownMenuTrigger asChild>
                                <Button variant="ghost" size="icon-sm">
                                  <MoreHorizontal className="h-4 w-4" />
                                </Button>
                              </DropdownMenuTrigger>
                              <DropdownMenuContent align="end">
                                <DropdownMenuItem
                                  onClick={() => setUserDetailId(u.id)}
                                >
                                  View details
                                </DropdownMenuItem>
                                <DropdownMenuItem
                                  onClick={() =>
                                    updateUser.mutate({
                                      id: u.id,
                                      banned: !u.banned,
                                    })
                                  }
                                >
                                  {u.banned ? "Unban" : "Ban / Kick"} user
                                </DropdownMenuItem>
                              </DropdownMenuContent>
                            </DropdownMenu>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="screener" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <KeyRound className="h-4 w-4" />
                {t("screenerPassword")}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex flex-wrap gap-2 items-end">
                <div className="flex-1 min-w-[200px]">
                  <label className="block text-caption font-medium text-muted-foreground mb-1">
                    {t("setScreenerPassword")}
                  </label>
                  <Input
                    type="password"
                    placeholder="••••••••"
                    value={screenerPassword}
                    onChange={(e) => setScreenerPassword(e.target.value)}
                    className="h-11"
                  />
                </div>
                <Button
                  onClick={() => {
                    if (screenerPassword.length >= 6)
                      setScreenerPasswordMutation.mutate(screenerPassword);
                    else addToast({ title: "Min 6 characters", type: "error" });
                  }}
                  disabled={screenerPassword.length < 6 || setScreenerPasswordMutation.isPending}
                >
                  {setScreenerPasswordMutation.isPending ? t("pleaseWait") : t("setScreenerPassword")}
                </Button>
              </div>
              <div>
                <Button
                  variant="outline"
                  onClick={() => generateTempPasswordMutation.mutate()}
                  disabled={generateTempPasswordMutation.isPending}
                >
                  {generateTempPasswordMutation.isPending
                    ? t("pleaseWait")
                    : t("generateTemporaryPassword")}
                </Button>
                {tempPassword && (
                  <div className="mt-3 p-3 rounded-xl bg-muted/60 flex items-center gap-2">
                    <code className="flex-1 font-mono text-body break-all">{tempPassword}</code>
                    <Button variant="outline" size="sm" onClick={copyTempPassword}>
                      {t("copyToClipboard")}
                    </Button>
                  </div>
                )}

              <div className="border-t border-border/50 pt-6 mt-6">
                <h3 className="text-title font-medium mb-2">Screener passes</h3>
                <p className="text-caption text-muted-foreground mb-3">
                  Create one-time, 7-day, or unlimited login passes for the screener account. Share the password with your screener.
                </p>
                <div className="flex flex-wrap gap-2 mb-4">
                  <Button
                    variant="outline"
                    onClick={() => createScreenerPassMutation.mutate("one_time")}
                    disabled={createScreenerPassMutation.isPending}
                  >
                    Create one-time pass
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => createScreenerPassMutation.mutate("7_day")}
                    disabled={createScreenerPassMutation.isPending}
                  >
                    Create 7-day pass
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => createScreenerPassMutation.mutate("unlimited")}
                    disabled={createScreenerPassMutation.isPending}
                  >
                    Create unlimited pass
                  </Button>
                </div>
                {newPassPassword && newPassType && (
                  <div className="mb-4 p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex flex-wrap items-center gap-2">
                    <span className="text-caption font-medium">New {newPassType.replace("_", "-")} pass:</span>
                    <code className="flex-1 font-mono text-body break-all">{newPassPassword}</code>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        navigator.clipboard.writeText(newPassPassword);
                        addToast({ title: t("copyToClipboard"), type: "success" });
                      }}
                    >
                      {t("copyToClipboard")}
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => { setNewPassPassword(null); setNewPassType(""); }}>
                      Dismiss
                    </Button>
                  </div>
                )}
                <div className="space-y-2 max-h-48 overflow-auto">
                  {screenerPasses.map((p) => (
                    <div
                      key={p.id}
                      className="flex items-center justify-between p-3 rounded-xl border border-border/50 text-body"
                    >
                      <span className="font-medium">{p.type.replace("_", "-")}</span>
                      <span className="text-caption text-muted-foreground">
                        {p.usedAt ? "Used" : p.expiresAt ? `Expires ${new Date(p.expiresAt).toLocaleDateString()}` : "Unlimited"}
                      </span>
                      <Badge variant={p.valid ? "success" : "secondary"}>{p.valid ? "Valid" : "Invalid"}</Badge>
                    </div>
                  ))}
                  {screenerPasses.length === 0 && !newPassPassword && (
                    <p className="text-caption text-muted-foreground">No screener passes yet. Create one above.</p>
                  )}
                </div>
              </div>
            </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="reports" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Flag className="h-4 w-4" />
                Reports
              </CardTitle>
            </CardHeader>
            <CardContent>
              {reports.length === 0 ? (
                <EmptyState
                  icon={Flag}
                  title="No reports"
                  description="User reports will appear here."
                />
              ) : (
                <div className="space-y-2">
                  {reports.map((r) => (
                    <div
                      key={r.id}
                      className="flex items-center justify-between p-4 rounded-2xl border border-border/50"
                    >
                      <p>{r.reason}</p>
                      <Badge>{r.status}</Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      <Dialog open={!!userDetailId} onOpenChange={(open) => !open && setUserDetailId(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>User details</DialogTitle>
          </DialogHeader>
          {userDetail && (
            <div className="space-y-2 text-body">
              <p><span className="text-muted-foreground">Username:</span> {userDetail.username}</p>
              <p><span className="text-muted-foreground">Email:</span> {userDetail.email ?? "—"}</p>
              <p><span className="text-muted-foreground">Display name:</span> {userDetail.displayName ?? "—"}</p>
              <p><span className="text-muted-foreground">Role:</span> {userDetail.role}</p>
              <p><span className="text-muted-foreground">Status:</span> {userDetail.banned ? "Banned" : "Active"}</p>
              {userDetail.cameraModel && <p><span className="text-muted-foreground">Camera:</span> {userDetail.cameraModel}</p>}
              {userDetail.bio && <p><span className="text-muted-foreground">Bio:</span> {userDetail.bio}</p>}
              {userDetail.instagramUsername && <p><span className="text-muted-foreground">Instagram:</span> {userDetail.instagramUsername}</p>}
              {userDetail.twitterUsername && <p><span className="text-muted-foreground">Twitter:</span> {userDetail.twitterUsername}</p>}
            </div>
          )}
        </DialogContent>
      </Dialog>
    </PageContainer>
  );
}
