"use client";

import React, { useMemo } from "react";
import { CameraInfo } from "@/lib/api";

interface CameraSelectorProps {
  cameras: CameraInfo[];
  value: string;
  onChange: (id: string) => void;
  loading?: boolean;
}

export function CameraSelector({ cameras, value, onChange, loading }: CameraSelectorProps) {
  const groups = useMemo(() => {
    const map = new Map<string, CameraInfo[]>();
    for (const c of cameras) {
      const cat = c.category || "Lainnya";
      if (!map.has(cat)) map.set(cat, []);
      map.get(cat)!.push(c);
    }
    return Array.from(map.entries());
  }, [cameras]);

  return (
    <div className="flex flex-col sm:flex-row sm:items-center gap-3">
      <label className="text-sm font-medium text-slate-300 whitespace-nowrap">
        📍 Pilih Lokasi (Samarinda)
      </label>
      <select
        value={value}
        disabled={loading || cameras.length === 0}
        onChange={(e) => onChange(e.target.value)}
        className="w-full sm:w-96 bg-slate-800 border border-slate-700 text-slate-100 text-sm rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
      >
        {cameras.length === 0 && <option value="">Memuat kamera...</option>}
        {groups.map(([cat, items]) => (
          <optgroup key={cat} label={cat} className="bg-slate-900 text-slate-400">
            {items.map((c) => (
              <option key={c.id} value={c.id} className="bg-slate-800 text-slate-100">
                {c.name}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
      <span className="text-xs text-slate-500">{cameras.length} kamera</span>
    </div>
  );
}
