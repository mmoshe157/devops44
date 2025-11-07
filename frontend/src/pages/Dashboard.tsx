import { useQuery } from '@tanstack/react-query'
import { Activity, CheckCircle, XCircle, Clock, TrendingUp } from 'lucide-react'
import { healthApi, taskApi } from '../lib/api'
import { formatDate, getStatusColor } from '../lib/utils'
import type { Task } from '../types'

export default function Dashboard() {
  // Fetch dashboard metrics
  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: async () => {
      const { data } = await healthApi.getHealth()
      return data
    },
    refetchInterval: 10000,
  })

  // Fetch recent tasks
  const { data: tasks = [] } = useQuery({
    queryKey: ['recentTasks'],
    queryFn: async () => {
      const { data } = await taskApi.getTasks({ limit: 10 })
      return data
    },
    refetchInterval: 5000,
  })

  // Calculate metrics
  const totalTasks = tasks.length
  const activeTasks = tasks.filter((t) => ['PENDING', 'PLANNING', 'EXECUTING', 'VALIDATING'].includes(t.status)).length
  const completedTasks = tasks.filter((t) => t.status === 'COMPLETED').length
  const failedTasks = tasks.filter((t) => t.status === 'FAILED').length
  const successRate = totalTasks > 0 ? ((completedTasks / totalTasks) * 100).toFixed(1) : '0'

  const metrics = [
    {
      label: 'Total Tasks',
      value: totalTasks,
      icon: Activity,
      color: 'text-blue-500',
      bgColor: 'bg-blue-500/10',
    },
    {
      label: 'Active',
      value: activeTasks,
      icon: Clock,
      color: 'text-yellow-500',
      bgColor: 'bg-yellow-500/10',
    },
    {
      label: 'Completed',
      value: completedTasks,
      icon: CheckCircle,
      color: 'text-green-500',
      bgColor: 'bg-green-500/10',
    },
    {
      label: 'Failed',
      value: failedTasks,
      icon: XCircle,
      color: 'text-red-500',
      bgColor: 'bg-red-500/10',
    },
  ]

  return (
    <div className="p-6 space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-gray-400 mt-1">System overview and recent activity</p>
      </div>

      {/* System Health Banner */}
      {health && (
        <div
          className={`p-4 rounded-lg border ${
            health.overall_status === 'healthy'
              ? 'bg-green-500/10 border-green-500/30'
              : health.overall_status === 'degraded'
              ? 'bg-yellow-500/10 border-yellow-500/30'
              : 'bg-red-500/10 border-red-500/30'
          }`}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div
                className={`w-3 h-3 rounded-full ${
                  health.overall_status === 'healthy'
                    ? 'bg-green-500'
                    : health.overall_status === 'degraded'
                    ? 'bg-yellow-500'
                    : 'bg-red-500'
                }`}
              />
              <div>
                <div className="text-white font-medium">
                  System Status: {health.overall_status === 'healthy' ? 'All Systems Operational' : 'System Issues Detected'}
                </div>
                <div className="text-sm text-gray-400">Last checked: {formatDate(new Date().toISOString())}</div>
              </div>
            </div>
            <a
              href="/health"
              className="text-sm text-blue-400 hover:text-blue-300 underline"
            >
              View Details
            </a>
          </div>
        </div>
      )}

      {/* Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((metric) => {
          const Icon = metric.icon
          return (
            <div
              key={metric.label}
              className="bg-gray-900 border border-gray-800 rounded-lg p-6"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-400 text-sm font-medium">{metric.label}</p>
                  <p className="text-3xl font-bold text-white mt-2">{metric.value}</p>
                </div>
                <div className={`${metric.bgColor} ${metric.color} p-3 rounded-lg`}>
                  <Icon className="w-6 h-6" />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Success Rate Card */}
      <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-white">Success Rate</h2>
          <TrendingUp className="w-5 h-5 text-green-500" />
        </div>
        <div className="flex items-end space-x-2">
          <span className="text-4xl font-bold text-white">{successRate}%</span>
          <span className="text-gray-400 mb-2">of tasks completed successfully</span>
        </div>
        <div className="mt-4 bg-gray-800 rounded-full h-2 overflow-hidden">
          <div
            className="bg-green-500 h-full transition-all duration-500"
            style={{ width: `${successRate}%` }}
          />
        </div>
      </div>

      {/* Recent Tasks */}
      <div className="bg-gray-900 border border-gray-800 rounded-lg">
        <div className="p-6 border-b border-gray-800">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-white">Recent Tasks</h2>
            <a href="/tasks" className="text-sm text-blue-400 hover:text-blue-300">
              View all →
            </a>
          </div>
        </div>
        <div className="divide-y divide-gray-800">
          {tasks.length === 0 ? (
            <div className="p-8 text-center text-gray-400">
              <p>No tasks yet. Create your first task!</p>
            </div>
          ) : (
            tasks.slice(0, 5).map((task: Task) => (
              <div
                key={task.id}
                className="p-4 hover:bg-gray-800/50 transition-colors cursor-pointer"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <span
                        className={`inline-block px-2 py-0.5 text-xs font-medium rounded ${getStatusColor(
                          task.status
                        )} text-white`}
                      >
                        {task.status}
                      </span>
                      <span className="text-xs text-gray-500 uppercase">{task.type}</span>
                    </div>
                    <h3 className="text-sm font-medium text-white">
                      {task.name || task.description}
                    </h3>
                    <p className="text-xs text-gray-400 mt-1">{formatDate(task.created_at)}</p>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Component Health Grid */}
      {health?.components && (
        <div className="bg-gray-900 border border-gray-800 rounded-lg p-6">
          <h2 className="text-lg font-semibold text-white mb-4">System Components</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {Object.entries(health.components).map(([name, component]: [string, any]) => (
              <div
                key={name}
                className="bg-gray-800 rounded-lg p-4 text-center"
              >
                <div
                  className={`w-12 h-12 mx-auto rounded-full flex items-center justify-center mb-2 ${
                    component.status === 'healthy'
                      ? 'bg-green-500/20 text-green-500'
                      : component.status === 'unconfigured'
                      ? 'bg-yellow-500/20 text-yellow-500'
                      : 'bg-red-500/20 text-red-500'
                  }`}
                >
                  <span className="text-xl">
                    {component.status === 'healthy'
                      ? '✓'
                      : component.status === 'unconfigured'
                      ? '⚠'
                      : '✗'}
                  </span>
                </div>
                <div className="text-xs font-medium text-gray-300">{name}</div>
                <div className="text-xs text-gray-500 capitalize mt-1">
                  {component.status}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
