import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Search, Filter, RefreshCw, Play, X, RotateCcw } from 'lucide-react'
import { taskApi } from '../lib/api'
import { formatDate, getStatusColor } from '../lib/utils'
import type { Task } from '../types'

export default function Tasks() {
  const queryClient = useQueryClient()
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [typeFilter, setTypeFilter] = useState<string>('all')
  const [selectedTask, setSelectedTask] = useState<Task | null>(null)

  // Fetch tasks
  const { data: tasks = [], isLoading } = useQuery({
    queryKey: ['tasks', statusFilter, typeFilter],
    queryFn: async () => {
      const params: any = { limit: 100 }
      if (statusFilter !== 'all') params.status = statusFilter
      const { data } = await taskApi.getTasks(params)
      return data
    },
    refetchInterval: 5000,
  })

  // Cancel task mutation
  const cancelTask = useMutation({
    mutationFn: (id: string) => taskApi.cancelTask(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    },
  })

  // Retry task mutation
  const retryTask = useMutation({
    mutationFn: (id: string) => taskApi.retryTask(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    },
  })

  // Filter tasks
  const filteredTasks = tasks.filter((task) => {
    const matchesSearch =
      searchQuery === '' ||
      task.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      task.description?.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesType = typeFilter === 'all' || task.type === typeFilter

    return matchesSearch && matchesType
  })

  // Status counts
  const statusCounts = {
    all: tasks.length,
    PENDING: tasks.filter((t) => t.status === 'PENDING').length,
    PLANNING: tasks.filter((t) => t.status === 'PLANNING').length,
    EXECUTING: tasks.filter((t) => t.status === 'EXECUTING').length,
    COMPLETED: tasks.filter((t) => t.status === 'COMPLETED').length,
    FAILED: tasks.filter((t) => t.status === 'FAILED').length,
  }

  return (
    <div className="h-full flex">
      {/* Task List */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-gray-900 border-b border-gray-800 p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-white">Tasks</h1>
              <p className="text-gray-400 mt-1">Manage and monitor all tasks</p>
            </div>
            <button
              onClick={() => queryClient.invalidateQueries({ queryKey: ['tasks'] })}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg text-white transition-colors"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
          </div>

          {/* Search */}
          <div className="relative mb-4">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search tasks..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {/* Filters */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <Filter className="w-4 h-4 text-gray-400" />
              <span className="text-sm text-gray-400">Status:</span>
              <div className="flex space-x-1">
                {['all', 'PENDING', 'PLANNING', 'EXECUTING', 'COMPLETED', 'FAILED'].map((status) => (
                  <button
                    key={status}
                    onClick={() => setStatusFilter(status)}
                    className={`px-3 py-1 rounded-lg text-xs font-medium transition-colors ${
                      statusFilter === status
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                    }`}
                  >
                    {status} ({status === 'all' ? statusCounts.all : statusCounts[status as keyof typeof statusCounts] || 0})
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Task List */}
        <div className="flex-1 overflow-auto">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500" />
            </div>
          ) : filteredTasks.length === 0 ? (
            <div className="flex items-center justify-center h-64 text-gray-400">
              <div className="text-center">
                <p className="text-lg mb-2">No tasks found</p>
                <p className="text-sm">Try adjusting your filters</p>
              </div>
            </div>
          ) : (
            <div className="divide-y divide-gray-800">
              {filteredTasks.map((task) => (
                <div
                  key={task.id}
                  onClick={() => setSelectedTask(task)}
                  className={`p-4 hover:bg-gray-800/50 cursor-pointer transition-colors ${
                    selectedTask?.id === task.id ? 'bg-gray-800/50 border-l-4 border-blue-500' : ''
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <span
                          className={`inline-block px-2 py-0.5 text-xs font-medium rounded ${getStatusColor(
                            task.status
                          )} text-white`}
                        >
                          {task.status}
                        </span>
                        <span className="text-xs text-gray-500 uppercase">{task.type}</span>
                        <span className="text-xs text-gray-500">•</span>
                        <span className="text-xs text-gray-500">{task.id.slice(0, 8)}</span>
                      </div>
                      <h3 className="text-sm font-medium text-white mb-1">
                        {task.name || 'Untitled Task'}
                      </h3>
                      <p className="text-sm text-gray-400 line-clamp-2">{task.description}</p>
                      <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
                        <span>Created: {formatDate(task.created_at)}</span>
                        {task.completed_at && <span>Completed: {formatDate(task.completed_at)}</span>}
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 ml-4">
                      {['PENDING', 'PLANNING', 'EXECUTING'].includes(task.status) && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            cancelTask.mutate(task.id)
                          }}
                          className="p-1.5 rounded hover:bg-gray-700 text-gray-400 hover:text-white transition-colors"
                          title="Cancel task"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      )}
                      {task.status === 'FAILED' && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            retryTask.mutate(task.id)
                          }}
                          className="p-1.5 rounded hover:bg-gray-700 text-gray-400 hover:text-white transition-colors"
                          title="Retry task"
                        >
                          <RotateCcw className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Task Detail Panel */}
      {selectedTask && (
        <div className="w-96 bg-gray-900 border-l border-gray-800 overflow-auto">
          <div className="p-6">
            <div className="flex items-start justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">Task Details</h2>
              <button
                onClick={() => setSelectedTask(null)}
                className="p-1 rounded hover:bg-gray-800 text-gray-400 hover:text-white transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              {/* Status */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Status</label>
                <div className="mt-1">
                  <span
                    className={`inline-block px-3 py-1 text-sm font-medium rounded ${getStatusColor(
                      selectedTask.status
                    )} text-white`}
                  >
                    {selectedTask.status}
                  </span>
                </div>
              </div>

              {/* ID */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Task ID</label>
                <div className="mt-1 text-sm text-white font-mono">{selectedTask.id}</div>
              </div>

              {/* Name */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Name</label>
                <div className="mt-1 text-sm text-white">{selectedTask.name || 'Untitled Task'}</div>
              </div>

              {/* Description */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Description</label>
                <div className="mt-1 text-sm text-white">{selectedTask.description}</div>
              </div>

              {/* Type */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Type</label>
                <div className="mt-1 text-sm text-white">{selectedTask.type}</div>
              </div>

              {/* Timestamps */}
              <div>
                <label className="text-xs text-gray-400 uppercase font-medium">Created</label>
                <div className="mt-1 text-sm text-white">{formatDate(selectedTask.created_at)}</div>
              </div>

              {selectedTask.completed_at && (
                <div>
                  <label className="text-xs text-gray-400 uppercase font-medium">Completed</label>
                  <div className="mt-1 text-sm text-white">{formatDate(selectedTask.completed_at)}</div>
                </div>
              )}

              {/* Results */}
              {selectedTask.results && (
                <div>
                  <label className="text-xs text-gray-400 uppercase font-medium">Results</label>
                  <pre className="mt-1 p-3 bg-gray-950 rounded text-xs text-gray-300 overflow-x-auto">
                    {JSON.stringify(selectedTask.results, null, 2)}
                  </pre>
                </div>
              )}

              {/* Error */}
              {selectedTask.error_message && (
                <div>
                  <label className="text-xs text-gray-400 uppercase font-medium">Error</label>
                  <div className="mt-1 p-3 bg-red-500/10 border border-red-500/30 rounded text-sm text-red-400">
                    {selectedTask.error_message}
                  </div>
                </div>
              )}

              {/* Actions */}
              <div className="pt-4 border-t border-gray-800 space-y-2">
                {['PENDING', 'PLANNING', 'EXECUTING'].includes(selectedTask.status) && (
                  <button
                    onClick={() => cancelTask.mutate(selectedTask.id)}
                    className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 rounded-lg text-white transition-colors"
                  >
                    <X className="w-4 h-4" />
                    <span>Cancel Task</span>
                  </button>
                )}
                {selectedTask.status === 'FAILED' && (
                  <button
                    onClick={() => retryTask.mutate(selectedTask.id)}
                    className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg text-white transition-colors"
                  >
                    <RotateCcw className="w-4 h-4" />
                    <span>Retry Task</span>
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
