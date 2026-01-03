/**
 * Messages Management Page - Placeholder for SMS/message management
 */

import { MessageSquare, MessagesSquare, Search, FileText, Users } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: MessagesSquare, title: "대화 목록", description: "모든 문자 대화를 한눈에 확인합니다" },
  { icon: Search, title: "메시지 검색", description: "키워드, 날짜, 발신자로 메시지를 찾습니다" },
  { icon: FileText, title: "템플릿 관리", description: "자주 사용하는 메시지를 템플릿으로 저장합니다" },
  { icon: Users, title: "그룹 관리", description: "연락처 그룹별로 메시지를 관리합니다" },
]

export function MessagesPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-green-500/10">
            <MessageSquare className="h-6 w-6 text-green-500" />
          </div>
          <div>
            <h1 className="text-xl font-medium">문자 관리</h1>
            <p className="text-sm text-muted-foreground">Message Management</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-green-500/10 text-green-500 text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              문자 메시지와 카카오톡 알림을 통합하여 관리할 수 있습니다.
              중요한 인증 코드, 결제 알림, 예약 확인 등을 쉽게 찾고 정리합니다.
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
                <div className="p-2 rounded-md bg-green-500/10">
                  <Icon className="h-4 w-4 text-green-500" />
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

export default MessagesPage
