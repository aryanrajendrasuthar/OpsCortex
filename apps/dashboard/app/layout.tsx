import type { Metadata } from "next";

import { Nav } from "@/components/nav";
import { AuthProvider } from "@/lib/auth-context";

import "./globals.css";

export const metadata: Metadata = {
  title: "OpsCortex · ContractMesh",
  description: "API contract inference and deploy-time breaking-change gate.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-white text-slate-900">
        <AuthProvider>
          <Nav />
          <main className="mx-auto max-w-5xl p-6">{children}</main>
        </AuthProvider>
      </body>
    </html>
  );
}
