/**
 * News Management Page - Placeholder for news aggregation
 */

import { Newspaper, Rss, FolderOpen, Bookmark, Filter } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: Rss, title: "뉴스 소스 관리", description: "관심 있는 뉴스 사이트와 RSS 피드를 등록합니다" },
  { icon: FolderOpen, title: "카테고리 분류", description: "기술, 경제, 스포츠 등 카테고리별로 정리합니다" },
  { icon: Bookmark, title: "북마크 저장", description: "나중에 읽을 기사를 저장하고 관리합니다" },
  { icon: Filter, title: "맞춤 필터", description: "키워드와 관심사 기반 뉴스 필터링을 설정합니다" },
]

export function NewsPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-red-500/10">
            <Newspaper className="h-6 w-6 text-red-500" />
          </div>
          <div>
            <h1 className="text-xl font-medium">뉴스 관리</h1>
            <p className="text-sm text-muted-foreground">News Aggregation</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-red-500/10 text-red-500 text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              다양한 뉴스 소스를 한 곳에 모아 효율적으로 뉴스를 소비할 수 있습니다.
              AI 기반 요약과 중요도 필터링으로 핵심 뉴스만 빠르게 파악합니다.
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
                <div className="p-2 rounded-md bg-red-500/10">
                  <Icon className="h-4 w-4 text-red-500" />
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

export default NewsPage
