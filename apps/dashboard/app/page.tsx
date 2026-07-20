"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/lib/auth-context";

export default function HomePage() {
  const { accessToken, ready } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!ready) return;
    router.replace(accessToken ? "/services" : "/login");
  }, [ready, accessToken, router]);

  return null;
}
