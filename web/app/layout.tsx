import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Workshop Slide Designer",
  description: "워크숍 PPT를 브랜드 컬러와 맞춤 레이아웃으로 자동 재디자인",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body className="min-h-screen bg-gradient-to-br from-indigo-500 to-purple-600">
        {children}
      </body>
    </html>
  );
}
