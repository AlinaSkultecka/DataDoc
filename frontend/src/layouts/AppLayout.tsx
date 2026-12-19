import { useState } from "react";
import { Outlet } from "react-router-dom";

import { Sidebar } from "@/layouts/Sidebar";
import { Header } from "@/layouts/Header";


export function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="app-layout">

      {/* Application sidebar */}
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      {/* Main application workspace */}
      <div className="app-workspace">

        {/* Application header */}
        <Header
          onMenuClick={() => setSidebarOpen(true)}
        />

        {/* Current application page */}
        <main className="app-content">
          <Outlet />
        </main>

      </div>

    </div>
  );
}