import { parsePartialJson } from "@langchain/core/output_parsers";
import { useStreamContext } from "@/providers/Stream";
import { AIMessage, Checkpoint, Message } from "@langchain/langgraph-sdk";
import { getContentString } from "../utils";
import { BranchSwitcher, CommandBar } from "./shared";
import { MarkdownText } from "../markdown-text";
import { LoadExternalComponent } from "@langchain/langgraph-sdk/react-ui";
import { cn } from "@/lib/utils";
import { ToolCalls, ToolResult } from "./tool-calls";
import { MessageContentComplex } from "@langchain/core/messages";
import { Fragment } from "react/jsx-runtime";
import { isAgentInboxInterruptSchema } from "@/lib/agent-inbox-interrupt";
import { ThreadView } from "../agent-inbox";
import { useQueryState, parseAsBoolean } from "nuqs";
import { GenericInterruptView } from "./generic-interrupt";
import { useArtifact } from "../artifact";
import GeminiSparkSVG from "@/components/icons/gemini";
import { useMemo, useState } from "react";

function CustomComponent({
  message,
  thread,
}: {
  message: Message;
  thread: ReturnType<typeof useStreamContext>;
}) {
  const artifact = useArtifact();
  const { values } = useStreamContext();
  const customComponents = values.ui?.filter(
    (ui) => ui.metadata?.message_id === message.id,
  );

  if (!customComponents?.length) return null;
  return (
    <Fragment key={message.id}>
      {customComponents.map((customComponent) => (
        <LoadExternalComponent
          key={customComponent.id}
          stream={thread}
          message={customComponent}
          meta={{ ui: customComponent, artifact }}
        />
      ))}
    </Fragment>
  );
}

function parseAnthropicStreamedToolCalls(
  content: MessageContentComplex[],
): AIMessage["tool_calls"] {
  const toolCallContents = content.filter((c) => c.type === "tool_use" && c.id);

  return toolCallContents.map((tc) => {
    const toolCall = tc as Record<string, any>;
    let json: Record<string, any> = {};
    if (toolCall?.input) {
      try {
        json = parsePartialJson(toolCall.input) ?? {};
      } catch {
        // Pass
      }
    }
    return {
      name: toolCall.name ?? "",
      id: toolCall.id ?? "",
      args: json,
      type: "tool_call",
    };
  });
}

interface InterruptProps {
  interruptValue?: unknown;
  isLastMessage: boolean;
  hasNoAIOrToolMessages: boolean;
}

function Interrupt({
  interruptValue,
  isLastMessage,
  hasNoAIOrToolMessages,
}: InterruptProps) {
  return (
    <>
      {isAgentInboxInterruptSchema(interruptValue) &&
        (isLastMessage || hasNoAIOrToolMessages) && (
          <ThreadView interrupt={interruptValue} />
        )}
      {interruptValue &&
        !isAgentInboxInterruptSchema(interruptValue) &&
        (isLastMessage || hasNoAIOrToolMessages) ? (
        <GenericInterruptView interrupt={interruptValue} />
      ) : null}
    </>
  );
}

export function AssistantMessage({
  message,
  isLoading,
  handleRegenerate,
}: {
  message: Message | undefined;
  isLoading: boolean;
  handleRegenerate: (parentCheckpoint: Checkpoint | null | undefined) => void;
}) {
  const content = message?.content ?? [];
  const contentString = getContentString(content);
  const [hideToolCalls] = useQueryState(
    "hideToolCalls",
    parseAsBoolean.withDefault(true),
  );

  const thread = useStreamContext();
  const isLastMessage =
    thread.messages[thread.messages.length - 1].id === message?.id;
  const hasNoAIOrToolMessages = !thread.messages.find(
    (m) => m.type === "ai" || m.type === "tool",
  );
  const meta = message ? thread.getMessagesMetadata(message) : undefined;
  const threadInterrupt = thread.interrupt;

  const parentCheckpoint = meta?.firstSeenState?.parent_checkpoint;
  const anthropicStreamedToolCalls = Array.isArray(content)
    ? parseAnthropicStreamedToolCalls(content)
    : undefined;

  const hasToolCalls =
    message &&
    "tool_calls" in message &&
    message.tool_calls &&
    message.tool_calls.length > 0;
  const toolCallsHaveContents =
    hasToolCalls &&
    message.tool_calls?.some(
      (tc) => tc.args && Object.keys(tc.args).length > 0,
    );
  const hasAnthropicToolCalls = !!anthropicStreamedToolCalls?.length;
  const isToolResult = message?.type === "tool";

  // Gemini-like: collapse very long answers by default with a toggle
  const [expanded, setExpanded] = useState(false);
  const shouldCollapse = useMemo(() => (contentString?.length ?? 0) > 1600, [contentString]);

  // Hide tool result messages completely when hideToolCalls is true
  if (isToolResult && hideToolCalls) {
    return null;
  }

  // Hide AI messages that only contain tool calls (no text content) when hideToolCalls is true
  if (hideToolCalls && !isToolResult && contentString.length === 0 && (hasToolCalls || hasAnthropicToolCalls)) {
    return null;
  }

  return (
    <div className="group mr-auto flex items-start gap-3">
      {/* AI avatar */}
      {!isToolResult && (
        <div className="mt-0.5 flex size-7 items-center justify-center rounded-full border bg-background">
          <GeminiSparkSVG size={16} />
        </div>
      )}
      <div className="flex max-w-3xl flex-col gap-2">
        {isToolResult ? (
          <>
            <ToolResult message={message} />
            <Interrupt
              interruptValue={threadInterrupt?.value}
              isLastMessage={isLastMessage}
              hasNoAIOrToolMessages={hasNoAIOrToolMessages}
            />
          </>
        ) : (
          <>
            {contentString.length > 0 && (
              <div className="py-1 space-y-3">
                {/* Split the URLs section from the main content */}
                {(() => {
                  const parts = contentString.split(/URLS:/i);
                  const mainContent = parts[0].trim();
                  const urlsSection = parts[1]?.trim();

                  // Extract <a href> links from the URL section
                  const linkRegex = /<a href="(.*?)".*?>(.*?)<\/a>/g;
                  const links = [];
                  let match;
                  while ((match = linkRegex.exec(urlsSection ?? "")) !== null) {
                    links.push({ href: match[1], text: match[2] }); 
                  }

                  return (
                    <>
                      {/* Main AI content inside a bubble */}
                      <div
                        className={cn(
                          "rounded-3xl border bg-background/60 px-4 py-3",
                          shouldCollapse && !expanded && "max-h-72 overflow-hidden",
                        )}
                      >
                        <MarkdownText allowHtml>{mainContent}</MarkdownText>
                      </div>
                      {shouldCollapse && (
                        <div className="-mt-2">
                          <button
                            className="text-primary text-sm font-medium hover:underline"
                            onClick={() => setExpanded((v) => !v)}
                          >
                            {expanded ? "Show less" : "Show more"}
                          </button>
                        </div>
                      )}

                      {/* Related links as clean cards */}
                      {links.length > 0 && (
                        <div className="mt-2 space-y-2">
                          <p className="text-muted-foreground text-xs font-semibold">
                            Related links
                          </p>
                          <div className="grid gap-2 sm:grid-cols-2">
                            {links.map((link, i) => {
                              const url = new URL(link.href);
                              const domain = url.hostname.replace("www.", "");
                              const favicon = `https://www.google.com/s2/favicons?domain=${url.hostname}&sz=64`;
                              return (
                                <a
                                  key={i}
                                  href={link.href}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="group/link flex items-center gap-3 rounded-xl border bg-background/50 p-3 transition-colors hover:bg-background"
                                >
                                  <img
                                    src={favicon}
                                    alt="favicon"
                                    className="size-5 rounded"
                                  />
                                  <div className="min-w-0">
                                    <p className="truncate text-sm font-medium">
                                      {link.text || domain}
                                    </p>
                                    <p className="truncate text-xs text-muted-foreground">
                                      {domain}
                                    </p>
                                  </div>
                                </a>
                              );
                            })}
                          </div>
                        </div>
                      )}
                    </>
                  );
                })()}
              </div>
            )}


            {!hideToolCalls && (
              <>
                {(hasToolCalls && toolCallsHaveContents && (
                  <ToolCalls toolCalls={message.tool_calls} />
                )) ||
                  (hasAnthropicToolCalls && (
                    <ToolCalls toolCalls={anthropicStreamedToolCalls} />
                  )) ||
                  (hasToolCalls && (
                    <ToolCalls toolCalls={message.tool_calls} />
                  ))}
              </>
            )}

            {message && (
              <CustomComponent
                message={message}
                thread={thread}
              />
            )}
            <Interrupt
              interruptValue={threadInterrupt?.value}
              isLastMessage={isLastMessage}
              hasNoAIOrToolMessages={hasNoAIOrToolMessages}
            />
            <div
              className={cn(
                "mr-auto flex items-center gap-2 transition-opacity",
                "opacity-0 group-focus-within:opacity-100 group-hover:opacity-100",
              )}
            >
              <BranchSwitcher
                branch={meta?.branch}
                branchOptions={meta?.branchOptions}
                onSelect={(branch) => thread.setBranch(branch)}
                isLoading={isLoading}
              />
              <CommandBar
                content={contentString}
                isLoading={isLoading}
                isAiMessage={true}
                handleRegenerate={() => handleRegenerate(parentCheckpoint)}
              />
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export function AssistantMessageLoading() {
  return (
    <div className="mr-auto flex items-start gap-2">
      <div className="relative flex items-center gap-2 rounded-2xl border bg-background/70 px-5 py-3 shadow-xs">
        <div className="h-2 w-2 animate-[pulse_1.2s_ease-in-out_infinite] rounded-full bg-foreground/70"></div>
        <div className="h-2 w-2 animate-[pulse_1.2s_ease-in-out_0.25s_infinite] rounded-full bg-foreground/70"></div>
        <div className="h-2 w-2 animate-[pulse_1.2s_ease-in-out_0.5s_infinite] rounded-full bg-foreground/70"></div>
        <div className="absolute inset-0 animate-[shine_1.6s_linear_infinite] rounded-2xl bg-gradient-to-r from-transparent via-foreground/5 to-transparent [mask-image:linear-gradient(90deg,transparent,black,transparent)]"></div>
      </div>
    </div>
  );
}