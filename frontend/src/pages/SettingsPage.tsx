/**
 * Settings Page - App configuration and preferences
 */

import { useState } from "react"
import { Moon, Sun, Monitor, Bell, Database, RefreshCw, Check } from "lucide-react"

type Theme = "light" | "dark" | "system"

export function SettingsPage() {
  const [theme, setTheme] = useState<Theme>("dark")
  const [notifications, setNotifications] = useState(true)
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [refreshInterval, setRefreshInterval] = useState(30)
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    // In a real app, this would persist to localStorage or backend
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="w-full max-w-3xl">
      <div className="mb-6">
        <h1 className="text-xl font-medium mb-1">설정</h1>
        <p className="text-sm text-muted-foreground">앱 환경을 설정합니다</p>
      </div>

      <div className="space-y-6">
        {/* Theme Settings */}
        <div className="p-4 rounded-lg bg-card border border-border/50">
          <div className="flex items-center gap-2 mb-4">
            <Sun className="h-4 w-4 text-muted-foreground" />
            <h2 className="text-sm font-medium">테마</h2>
          </div>
          <div className="grid grid-cols-3 gap-2">
            {[
              { value: "light" as Theme, label: "라이트", icon: Sun },
              { value: "dark" as Theme, label: "다크", icon: Moon },
              { value: "system" as Theme, label: "시스템", icon: Monitor },
            ].map(({ value, label, icon: Icon }) => (
              <button
                key={value}
                onClick={() => setTheme(value)}
                className={`flex items-center justify-center gap-2 p-3 rounded-md transition-colors ${
                  theme === value
                    ? "bg-primary text-primary-foreground"
                    : "bg-secondary hover:bg-secondary/80"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span className="text-sm">{label}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Notification Settings */}
        <div className="p-4 rounded-lg bg-card border border-border/50">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Bell className="h-4 w-4 text-muted-foreground" />
              <div>
                <h2 className="text-sm font-medium">알림</h2>
                <p className="text-xs text-muted-foreground">랭킹 변동 시 알림 받기</p>
              </div>
            </div>
            <button
              onClick={() => setNotifications(!notifications)}
              className={`w-11 h-6 rounded-full transition-colors ${
                notifications ? "bg-primary" : "bg-secondary"
              }`}
            >
              <div
                className={`w-5 h-5 rounded-full bg-white shadow-sm transition-transform ${
                  notifications ? "translate-x-5" : "translate-x-0.5"
                }`}
              />
            </button>
          </div>
        </div>

        {/* Auto Refresh Settings */}
        <div className="p-4 rounded-lg bg-card border border-border/50">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <RefreshCw className="h-4 w-4 text-muted-foreground" />
              <div>
                <h2 className="text-sm font-medium">자동 새로고침</h2>
                <p className="text-xs text-muted-foreground">데이터 자동 갱신</p>
              </div>
            </div>
            <button
              onClick={() => setAutoRefresh(!autoRefresh)}
              className={`w-11 h-6 rounded-full transition-colors ${
                autoRefresh ? "bg-primary" : "bg-secondary"
              }`}
            >
              <div
                className={`w-5 h-5 rounded-full bg-white shadow-sm transition-transform ${
                  autoRefresh ? "translate-x-5" : "translate-x-0.5"
                }`}
              />
            </button>
          </div>
          {autoRefresh && (
            <div className="flex items-center gap-3">
              <span className="text-xs text-muted-foreground">갱신 주기</span>
              <select
                value={refreshInterval}
                onChange={(e) => setRefreshInterval(Number(e.target.value))}
                className="h-8 px-2 rounded-md bg-secondary border-0 text-sm focus:outline-none focus:ring-1 focus:ring-border"
              >
                <option value={15}>15분</option>
                <option value={30}>30분</option>
                <option value={60}>1시간</option>
                <option value={120}>2시간</option>
              </select>
            </div>
          )}
        </div>

        {/* Data Settings */}
        <div className="p-4 rounded-lg bg-card border border-border/50">
          <div className="flex items-center gap-2 mb-4">
            <Database className="h-4 w-4 text-muted-foreground" />
            <h2 className="text-sm font-medium">데이터</h2>
          </div>
          <div className="space-y-3">
            <button className="w-full flex items-center justify-between p-3 rounded-md bg-secondary/50 hover:bg-secondary transition-colors">
              <span className="text-sm">캐시 비우기</span>
              <span className="text-xs text-muted-foreground">로컬 데이터 삭제</span>
            </button>
            <button className="w-full flex items-center justify-between p-3 rounded-md bg-secondary/50 hover:bg-secondary transition-colors">
              <span className="text-sm">소비 패턴 초기화</span>
              <span className="text-xs text-muted-foreground">저장된 지출 정보 삭제</span>
            </button>
          </div>
        </div>

        {/* Save Button */}
        <button
          onClick={handleSave}
          className="w-full flex items-center justify-center gap-2 py-3 rounded-md bg-primary text-primary-foreground font-medium hover:opacity-90 transition-opacity"
        >
          {saved ? (
            <>
              <Check className="h-4 w-4" />
              저장됨
            </>
          ) : (
            "설정 저장"
          )}
        </button>

        {/* App Info */}
        <div className="text-center text-xs text-muted-foreground space-y-1">
          <p>Alfred - Your Personal Finance Assistant v1.0.0</p>
        </div>
      </div>
    </div>
  )
}

export default SettingsPage
