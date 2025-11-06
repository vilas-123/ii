"use client";

import { Thread } from "@/components/thread";
import { StreamProvider } from "@/providers/Stream";
import { ThreadProvider } from "@/providers/Thread";
import { ArtifactProvider } from "@/components/thread/artifact";
import { Toaster } from "@/components/ui/sonner";
import React, { useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AssistantMessageLoading } from "@/components/thread/messages/ai";

function PageContent(): React.ReactNode {
  const router = useRouter();
  const searchParams = useSearchParams();

  // Auto-redirect root to prefilled params if not provided
  useEffect(() => {
    const apiUrl = searchParams.get("apiUrl");
    const assistantId = searchParams.get("assistantId");
    if (!apiUrl || !assistantId) {
      router.replace("/?apiUrl=https://jainil.e42.ai&assistantId=my_agent");
    }
  }, [router, searchParams]);

  return (
    <>
      <Toaster />
      <ThreadProvider>
        <StreamProvider>
          <ArtifactProvider>
            <Thread />
          </ArtifactProvider>
        </StreamProvider>
      </ThreadProvider>
    </>
  );
}

export default function DemoPage(): React.ReactNode {
  return (
    <React.Suspense
      fallback={
        <div className="flex min-h-screen w-full items-center justify-center">
          <AssistantMessageLoading />
        </div>
      }
    >
      <PageContent />
    </React.Suspense>
  );
}
