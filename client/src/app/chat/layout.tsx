import { Sidebar } from "@/components/Sidebar";
import React from "react";

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <div className="min-h-dvh bg-gradient-to-b from-slate-50 to-slate-100">
      <div className="flex">
        {/* Sidebar: hidden on mobile, shown from md up */}
        <div className="hidden md:block">
          <Sidebar />
        </div>

        {/* Main content area */}
        <main className="flex-1 min-w-0">
          {/* Header */}
          <header className="bg-white border-b border-slate-200 p-3 fixed top-0 left-0 md:left-64 right-0 z-10">
            <h1 className="text-xl md:text-2xl font-bold font-sans bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              Chat
            </h1>
            <p className="hidden md:block text-sm text-slate-600 mt-2">
              Communication center for all conversations
            </p>
          </header>
          {/* Page Content */}
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;