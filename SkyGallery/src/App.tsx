import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ToastProvider } from "@/ui/Toast";
import { CommandPaletteProvider } from "@/hooks/useCommandPalette";
import { ThemeProvider } from "@/hooks/useTheme";
import { AuthProvider } from "@/hooks/useAuth";
import { SettingsProvider } from "@/hooks/useSettings";
import { Screensaver } from "@/components/Screensaver";
import { SettingsApply } from "@/components/SettingsApply";
import { SplashScreen } from "@/components/SplashScreen";
import { AppShell } from "@/layout/AppShell";
import { Gallery } from "@/pages/Gallery";
import { Upload } from "@/pages/Upload";
import { Search } from "@/pages/Search";
import { Moderation } from "@/pages/Moderation";
import { Admin } from "@/pages/Admin";
import { Settings } from "@/pages/Settings";
import { PhotoDetail } from "@/pages/PhotoDetail";
import { Login } from "@/pages/Login";
import { ForgotPassword } from "@/pages/ForgotPassword";
import { ResetPassword } from "@/pages/ResetPassword";
import { AuthGate } from "@/components/AuthGate";
import { RequireAuth } from "@/components/RequireAuth";
import { OfflineWarning } from "@/components/OfflineWarning";
import { BetaBanner } from "@/components/BetaBanner";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60 * 1000,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <SplashScreen>
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <SettingsProvider>
          <SettingsApply />
          <AuthProvider>
            <ToastProvider>
            <CommandPaletteProvider>
              <Screensaver>
                <BrowserRouter>
                  <AuthGate
                    app={
                  <div className="flex flex-col h-full min-h-0" data-app-shell>
                  <OfflineWarning />
                  <BetaBanner />
                  <div className="flex-1 flex flex-col min-h-0">
                  <Routes>
                    <Route path="/" element={<AppShell />}>
                      <Route index element={<Gallery />} />
                      <Route path="upload" element={<RequireAuth><Upload /></RequireAuth>} />
                      <Route path="search" element={<Search />} />
                      <Route path="moderation" element={<RequireAuth><Moderation /></RequireAuth>} />
                      <Route path="admin" element={<RequireAuth><Admin /></RequireAuth>} />
                      <Route path="settings" element={<RequireAuth><Settings /></RequireAuth>} />
                      <Route path="photo/:id" element={<PhotoDetail />} />
                      <Route path="login" element={<Login />} />
                      <Route path="forgot-password" element={<ForgotPassword />} />
                      <Route path="reset-password" element={<ResetPassword />} />
                    </Route>
                  </Routes>
                  </div>
                  </div>
                    }
                  />
                </BrowserRouter>
              </Screensaver>
            </CommandPaletteProvider>
          </ToastProvider>
        </AuthProvider>
        </SettingsProvider>
      </ThemeProvider>
    </QueryClientProvider>
    </SplashScreen>
  );
}

export default App;
