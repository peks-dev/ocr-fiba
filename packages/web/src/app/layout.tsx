import type { Metadata, Viewport } from "next";
import { Archivo } from "next/font/google";

import { AppToaster } from "@/components/app-toaster";
import { ThemeProvider } from "@/components/theme-provider";
import "./globals.css";

// Swap this import to change the app typography. The width axis feeds the
// condensed "font-score" utility used for jersey numbers and scores.
const textFont = Archivo({ subsets: ["latin"], axes: ["wdth"], variable: "--font-text" });

export const metadata: Metadata = {
  title: { default: "FIBA OCR", template: "%s · FIBA OCR" },
  description: "Turn FIBA scoresheets into structured data.",
};

export const viewport: Viewport = {
  viewportFit: "cover",
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#171b23" },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning className={`${textFont.variable} h-full antialiased`}>
      <body className="min-h-full">
        <ThemeProvider>
          {children}
          <AppToaster />
        </ThemeProvider>
      </body>
    </html>
  );
}
