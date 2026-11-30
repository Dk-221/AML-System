import { Analytics } from "@vercel/analytics/next"
import type { Metadata, Viewport } from "next"
import "./globals.css"

export const metadata: Metadata = {
  title: "AML_System | Financial Crime Monitoring",
  description: "Analyst operations workspace for transaction monitoring, suspicious activity review, customer risk and AML case management.",
  applicationName: "AML_System",
  generator: "Next.js",
}

export const viewport: Viewport = {
  colorScheme: "dark light",
  themeColor: "#101820",
  width: "device-width",
  initialScale: 1,
}

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" className="dark"><body className="antialiased">{children}{process.env.NODE_ENV === "production" && <Analytics />}</body></html>
}
