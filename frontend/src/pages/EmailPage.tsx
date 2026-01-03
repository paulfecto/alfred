/**
 * Email Management Page - Placeholder for email integration
 */

import { Mail, Inbox, Send, FolderOpen, Search } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: Inbox, title: "통합 받은 편지함", description: "여러 이메일 계정을 한 곳에서 관리합니다" },
  { icon: Send, title: "이메일 작성", description: "빠르게 이메일을 작성하고 발송합니다" },
  { icon: FolderOpen, title: "폴더 정리", description: "라벨과 폴더로 이메일을 체계적으로 분류합니다" },
  { icon: Search, title: "고급 검색", description: "날짜, 발신자, 키워드로 이메일을 찾습니다" },
]

export function EmailPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-blue-500/10">
            <Mail className="h-6 w-6 text-blue-500" />
          </div>
          <div>
            <h1 className="text-xl font-medium">이메일 관리</h1>
            <p className="text-sm text-muted-foreground">Email Management</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-blue-500/10 text-blue-500 text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              Gmail, Outlook 등 여러 이메일 계정을 연동하여 한 곳에서 관리할 수 있습니다.
              스마트 필터링과 AI 요약 기능으로 중요한 이메일을 놓치지 않습니다.
            </p>
          </div>
        </div>
      </div>

      {/* Planned Features */}
      <div className="p-4 rounded-lg bg-card border border-border/50">
        <h2 className="text-sm font-medium mb-4">예정된 기능</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {PLANNED_FEATURES.map(({ icon: Icon, title, description }) => (
            <div
              key={title}
              className="p-4 rounded-lg bg-secondary/30 border border-border/30"
            >
              <div className="flex items-start gap-3">
                <div className="p-2 rounded-md bg-blue-500/10">
                  <Icon className="h-4 w-4 text-blue-500" />
                </div>
                <div>
                  <p className="text-sm font-medium">{title}</p>
                  <p className="text-xs text-muted-foreground mt-1">{description}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default EmailPage
