import type { Metadata } from "next";
import { Fraunces, Outfit, Noto_Sans_Devanagari } from "next/font/google";
import { AuthProvider } from "@/hooks/useAuth";
import "./globals.css";

const sans = Outfit({ subsets: ["latin"], variable: "--font-sans" });
const display = Fraunces({ subsets: ["latin"], variable: "--font-display" });
const hindi = Noto_Sans_Devanagari({ subsets: ["devanagari"], weight: ["400", "600", "700"], variable: "--font-hindi" });

export const metadata: Metadata = {
  title: "DukaanFlow",
  description: "Your Business Speaks. AI Gets the Work Done.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${sans.variable} ${display.variable} ${hindi.variable} antialiased`}>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
