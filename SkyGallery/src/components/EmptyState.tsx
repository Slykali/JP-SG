import { LucideIcon } from "lucide-react";
import { Button } from "@/ui/Button";
import { cn } from "@/lib/utils";

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description?: string;
  action?: { label: string; onClick: () => void };
  className?: string;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center py-24 px-8 text-center",
        className
      )}
      role="status"
      aria-label={`${title}. ${description ?? ""}`}
    >
      <div className="rounded-full bg-muted/60 dark:bg-muted/50 p-6 mb-6">
        <Icon className="h-11 w-11 text-muted-foreground" aria-hidden />
      </div>
      <h2 className="text-title-lg font-semibold text-foreground mb-2 tracking-tight">{title}</h2>
      {description && (
        <p className="text-body text-muted-foreground max-w-sm mb-8 leading-relaxed">
          {description}
        </p>
      )}
      {action && (
        <Button onClick={action.onClick} size="lg" className="rounded-xl">
          {action.label}
        </Button>
      )}
    </div>
  );
}
