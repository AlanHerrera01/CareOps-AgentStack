import { createContext, useContext } from "react";
import type { Incident } from "@/services/demo/model";
export interface Ops {
  rows: Incident[];
  ttl: number;
  setTTL: (v: number) => void;
  now: number;
  role: number;
  dark: boolean;
  toggle: () => void;
  setRole: (r: number) => void;
  inject: (s: number, title?: string) => void;
  move: (id: string, k: number, note?: string) => void;
  reset: () => void;
}
export const Context = createContext<Ops | null>(null);
export function useOps() {
  const value = useContext(Context);
  if (!value) throw Error("Missing provider");
  return value;
}
