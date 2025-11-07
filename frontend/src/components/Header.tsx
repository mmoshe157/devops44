import { Bell, Search, Moon, Sun, MessageSquare } from 'lucide-react'
import { useState } from 'react'

interface HeaderProps {
  onToggleChat: () => void
  chatOpen: boolean
}

export default function Header({ onToggleChat, chatOpen }: HeaderProps) {
  const [darkMode, setDarkMode] = useState(true)

  return (
    <header className="h-16 bg-gray-900 border-b border-gray-800 flex items-center justify-between px-6">
      {/* Breadcrumbs / Search */}
      <div className="flex items-center flex-1 max-w-2xl">
        <div className="relative w-full">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search tasks, workflows... (Cmd+K)"
            className="w-full pl-10 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center space-x-2 ml-4">
        {/* Theme toggle */}
        <button
          onClick={() => setDarkMode(!darkMode)}
          className="p-2 rounded-lg hover:bg-gray-800 text-gray-400 hover:text-white transition-colors"
          title="Toggle theme"
        >
          {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
        </button>

        {/* Notifications */}
        <button
          className="p-2 rounded-lg hover:bg-gray-800 text-gray-400 hover:text-white transition-colors relative"
          title="Notifications"
        >
          <Bell className="w-5 h-5" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </button>

        {/* Chat toggle */}
        <button
          onClick={onToggleChat}
          className={`p-2 rounded-lg transition-colors ${
            chatOpen
              ? 'bg-blue-600 text-white'
              : 'hover:bg-gray-800 text-gray-400 hover:text-white'
          }`}
          title="Toggle AI Chat"
        >
          <MessageSquare className="w-5 h-5" />
        </button>

        {/* User menu */}
        <div className="ml-2 flex items-center space-x-3">
          <div className="text-right">
            <div className="text-sm font-medium text-white">Admin User</div>
            <div className="text-xs text-gray-400">admin@agentic-ops</div>
          </div>
          <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center text-white text-sm font-medium">
            A
          </div>
        </div>
      </div>
    </header>
  )
}
