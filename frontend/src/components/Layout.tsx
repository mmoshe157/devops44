import { Outlet } from 'react-router-dom'
import { useState } from 'react'
import Sidebar from './Sidebar'
import Header from './Header'
import ChatPanel from './ChatPanel'

export default function Layout() {
  const [chatOpen, setChatOpen] = useState(false)

  return (
    <div className="h-screen flex bg-gray-950 text-white">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <Header onToggleChat={() => setChatOpen(!chatOpen)} chatOpen={chatOpen} />

        {/* Page Content */}
        <div className="flex-1 flex overflow-hidden">
          <main className="flex-1 overflow-auto">
            <Outlet />
          </main>

          {/* Chat Panel */}
          <ChatPanel isOpen={chatOpen} onClose={() => setChatOpen(false)} />
        </div>
      </div>
    </div>
  )
}
