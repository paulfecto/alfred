/**
 * Notes Management Page - Placeholder for notes and memo management
 */

import { StickyNote, Plus, FolderOpen, Tag, Search } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: Plus, title: "노트 작성", description: "마크다운 지원 에디터로 노트를 작성합니다" },
  { icon: FolderOpen, title: "폴더 정리", description: "노트를 폴더와 노트북으로 체계적으로 분류합니다" },
  { icon: Tag, title: "태그 관리", description: "태그를 활용해 노트를 빠르게 찾습니다" },
  { icon: Search, title: "전문 검색", description: "노트 내용 전체에서 키워드를 검색합니다" },
]

export function NotesPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-amber-500/10">
            <StickyNote className="h-6 w-6 text-amber-500" />
          </div>
          <div>
            <h1 className="text-xl font-medium">노트 관리</h1>
            <p className="text-sm text-muted-foreground">Notes Management</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-amber-500/10 text-amber-500 text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              아이디어, 메모, 할일 등을 빠르게 기록하고 관리할 수 있습니다.
              Notion, Apple Notes 등과 연동하여 모든 노트를 한 곳에서 확인합니다.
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
                <div className="p-2 rounded-md bg-amber-500/10">
                  <Icon className="h-4 w-4 text-amber-500" />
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

export default NotesPage
