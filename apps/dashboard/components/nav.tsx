"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";

import { useAuth } from "@/lib/auth-context";

export function Nav() {
  const { accessToken, logout } = useAuth();
  const router = useRouter();

  if (!accessToken) return null;

  return (
    <nav className="flex items-center gap-6 border-b border-slate-200 px-6 py-4 text-sm">
      <span className="font-semibold">OpsCortex · ContractMesh</span>
      <Link href="/services" className="text-slate-600 hover:text-slate-900">
        Services
      </Link>
      <Link href="/contracts" className="text-slate-600 hover:text-slate-900">
        Contracts
      </Link>
      <Link href="/violations" className="text-slate-600 hover:text-slate-900">
        Violations
      </Link>
      <button
        className="ml-auto text-slate-500 hover:text-slate-900"
        onClick={async () => {
          await logout();
          router.push("/login");
        }}
      >
        Log out
      </button>
    </nav>
  );
}
