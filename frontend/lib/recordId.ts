"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

export function useRecordId() {
  const params = useParams<{ id: string }>();
  const [id, setId] = useState("");

  useEffect(() => {
    const fromPath = window.location.pathname.replace(/\/$/, "").split("/").pop() || "";
    if (fromPath && fromPath !== "demo") {
      setId(fromPath);
      return;
    }
    setId(params.id && params.id !== "demo" ? params.id : "");
  }, [params.id]);

  return id;
}

export function formatStatus(value: string) {
  return value.replaceAll("_", " ");
}
