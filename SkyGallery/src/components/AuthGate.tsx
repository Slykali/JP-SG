import { useAuth } from "@/hooks/useAuth";

interface AuthGateProps {
  app: React.ReactNode;
}

/** Always shows the app shell; login is a route (/login). Unauthenticated users can view gallery. */
export function AuthGate({ app }: AuthGateProps) {
  const { isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="animate-pulse text-muted-foreground text-caption">
          Loading…
        </div>
      </div>
    );
  }

  return <>{app}</>;
}
