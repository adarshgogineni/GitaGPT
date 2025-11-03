import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Bhagavad Gita Chatbot",
  description: "Ask questions to the Bhagavad Gita and receive insights from ancient wisdom",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
