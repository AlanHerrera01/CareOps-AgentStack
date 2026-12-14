import { AlertTriangle, Inbox, Loader2 } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export function LoadingState({ message }: { message: string }) {
  return (
    <Card>
      <CardContent className="text-muted-foreground flex items-center gap-3 py-8 text-sm">
        <Loader2 className="text-primary size-5 animate-spin" aria-hidden="true" />
        <p role="status">{message}</p>
      </CardContent>
    </Card>
  );
}

export function ErrorState({
  message,
  retryLabel,
  onRetry,
  children,
}: {
  message: string;
  retryLabel: string;
  onRetry: () => void;
  children?: ReactNode;
}) {
  return (
    <Card className="border-critical/20 bg-critical/5">
      <CardContent className="flex flex-col gap-4 py-6">
        <div className="flex items-start gap-3">
          <AlertTriangle className="text-critical mt-0.5 size-5" aria-hidden="true" />
          <div className="space-y-1">
            <p className="text-critical font-medium">{message}</p>
            {children}
          </div>
        </div>
        <Button variant="outline" size="sm" className="self-start" onClick={onRetry}>
          {retryLabel}
        </Button>
      </CardContent>
    </Card>
  );
}

export function EmptyState({ title, description }: { title: string; description: string }) {
  return (
    <Card className="border-dashed">
      <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
        <span className="bg-muted text-muted-foreground flex size-11 items-center justify-center rounded-full">
          <Inbox className="size-5" aria-hidden="true" />
        </span>
        <div className="space-y-1">
          <p className="font-medium">{title}</p>
          <p className="text-muted-foreground text-sm">{description}</p>
        </div>
      </CardContent>
    </Card>
  );
}
