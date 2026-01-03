/**
 * Alfred - useWebSocket Hook
 * Real-time updates via WebSocket connection
 */

import { useState, useEffect, useSyncExternalStore } from "react"
import { createWebSocketConnection } from "@/services/api"
import type { WebSocketMessage } from "@/types/card"

type ConnectionStatus = "connecting" | "connected" | "disconnected" | "error"

interface UseWebSocketOptions {
  autoConnect?: boolean
  reconnectInterval?: number
  maxReconnectAttempts?: number
  onMessage?: (message: WebSocketMessage) => void
  onError?: (error: Event) => void
  onStatusChange?: (status: ConnectionStatus) => void
}

interface UseWebSocketReturn {
  status: ConnectionStatus
  lastMessage: WebSocketMessage | null
  lastUpdate: Date | null
  connect: () => void
  disconnect: () => void
  isConnected: boolean
}

// Create a WebSocket manager class to handle connection lifecycle
class WebSocketManager {
  private ws: WebSocket | null = null
  private status: ConnectionStatus = "disconnected"
  private lastMessage: WebSocketMessage | null = null
  private lastUpdate: Date | null = null
  private reconnectAttempts = 0
  private reconnectTimeout: ReturnType<typeof setTimeout> | null = null
  private listeners = new Set<() => void>()

  private reconnectInterval: number
  private maxReconnectAttempts: number
  private onMessage?: (message: WebSocketMessage) => void
  private onError?: (error: Event) => void
  private onStatusChange?: (status: ConnectionStatus) => void

  constructor(options: {
    reconnectInterval: number
    maxReconnectAttempts: number
    onMessage?: (message: WebSocketMessage) => void
    onError?: (error: Event) => void
    onStatusChange?: (status: ConnectionStatus) => void
  }) {
    this.reconnectInterval = options.reconnectInterval
    this.maxReconnectAttempts = options.maxReconnectAttempts
    this.onMessage = options.onMessage
    this.onError = options.onError
    this.onStatusChange = options.onStatusChange
  }

  private updateStatus(newStatus: ConnectionStatus) {
    this.status = newStatus
    this.onStatusChange?.(newStatus)
    this.notify()
  }

  private notify() {
    this.listeners.forEach(listener => listener())
  }

  subscribe = (listener: () => void) => {
    this.listeners.add(listener)
    return () => this.listeners.delete(listener)
  }

  getSnapshot = () => ({
    status: this.status,
    lastMessage: this.lastMessage,
    lastUpdate: this.lastUpdate,
  })

  connect = () => {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return
    }

    this.updateStatus("connecting")

    try {
      this.ws = createWebSocketConnection(
        (data: unknown) => {
          const message = data as WebSocketMessage
          this.lastMessage = message
          this.lastUpdate = new Date()
          this.onMessage?.(message)
          this.notify()
        },
        (error: Event) => {
          this.updateStatus("error")
          this.onError?.(error)
        }
      )

      this.ws.onopen = () => {
        this.updateStatus("connected")
        this.reconnectAttempts = 0
      }

      this.ws.onclose = () => {
        this.updateStatus("disconnected")

        // Attempt to reconnect
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
          this.reconnectTimeout = setTimeout(() => {
            this.reconnectAttempts++
            this.connect()
          }, this.reconnectInterval)
        }
      }
    } catch (err) {
      console.error("Failed to create WebSocket connection:", err)
      this.updateStatus("error")
    }
  }

  disconnect = () => {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
      this.reconnectTimeout = null
    }

    if (this.ws) {
      this.ws.close()
      this.ws = null
    }

    this.updateStatus("disconnected")
  }
}

export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const {
    autoConnect = true,
    reconnectInterval = 5000,
    maxReconnectAttempts = 5,
    onMessage,
    onError,
    onStatusChange,
  } = options

  // Create manager using useState with lazy initializer (runs once)
  const [manager] = useState(
    () =>
      new WebSocketManager({
        reconnectInterval,
        maxReconnectAttempts,
        onMessage,
        onError,
        onStatusChange,
      })
  )

  // Use useSyncExternalStore for state synchronization
  const state = useSyncExternalStore(
    manager.subscribe,
    manager.getSnapshot,
    manager.getSnapshot
  )

  // Auto-connect on mount and disconnect on unmount
  useEffect(() => {
    if (autoConnect) {
      manager.connect()
    }

    return () => {
      manager.disconnect()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoConnect])

  return {
    status: state.status,
    lastMessage: state.lastMessage,
    lastUpdate: state.lastUpdate,
    connect: manager.connect,
    disconnect: manager.disconnect,
    isConnected: state.status === "connected",
  }
}

// Format relative time for display
export function formatRelativeTime(date: Date | null): string {
  if (!date) return "업데이트 없음"

  const now = new Date()
  const diffSeconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (diffSeconds < 5) return "방금 전"
  if (diffSeconds < 60) return `${diffSeconds}초 전`
  if (diffSeconds < 3600) return `${Math.floor(diffSeconds / 60)}분 전`
  if (diffSeconds < 86400) return `${Math.floor(diffSeconds / 3600)}시간 전`
  return `${Math.floor(diffSeconds / 86400)}일 전`
}
