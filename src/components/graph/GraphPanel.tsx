"use client";

import { XIcon } from "lucide-react";
import GraphVisualization from "./GraphVisualization";

export default function GraphPanel({ data, onClose }: { data: any; onClose: () => void }) {
  return (
    <div className="absolute inset-0 flex min-w-[30vw] flex-col">
      <div className="grid grid-cols-[1fr_auto] border-b p-4">
        <div className="truncate overflow-hidden font-semibold">Process Knowledge Graph</div>
        <button
          onClick={onClose}
          className="cursor-pointer"
        >
          <XIcon className="size-5" />
        </button>
      </div>
      <div className="relative flex-grow">
        <div className="h-full w-full">
          <GraphVisualization data={data} />
        </div>
      </div>
    </div>
  );
}


