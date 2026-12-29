import type { NextConfig } from "next";

const staticExport = process.env.STATIC_EXPORT === "1";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  ...(staticExport
    ? {
        output: "export",
        trailingSlash: true,
        basePath: "/dukaanflow",
        images: { unoptimized: true },
      }
    : {}),
};

export default nextConfig;
