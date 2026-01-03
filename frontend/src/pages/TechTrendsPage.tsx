/**
 * Tech Trends Page - Placeholder for tech trends and papers
 */

import { Cpu, FileText, TrendingUp, Bookmark, Bell } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: FileText, title: "논문 트래킹", description: "arXiv, PapersWithCode 등의 최신 논문을 추적합니다" },
  { icon: TrendingUp, title: "기술 트렌드", description: "GitHub 트렌딩, Hacker News 등 기술 동향을 확인합니다" },
  { icon: Bookmark, title: "읽기 목록", description: "관심 있는 논문과 글을 저장하고 정리합니다" },
  { icon: Bell, title: "알림 설정", description: "키워드 기반 새 논문/트렌드 알림을 받습니다" },
]

export function TechTrendsPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-purple-500/10">
            <Cpu className="h-6 w-6 text-purple-500" />
          </div>
          <div>
            <h1 className="text-xl font-medium">기술 동향</h1>
            <p className="text-sm text-muted-foreground">Tech Trends & Papers</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-purple-500/10 text-purple-500 text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              AI/ML 논문, 오픈소스 프로젝트, 기술 블로그 등 최신 기술 동향을 한눈에 파악합니다.
              관심 분야의 새로운 논문이나 트렌드가 등장하면 알림을 받을 수 있습니다.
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
                <div className="p-2 rounded-md bg-purple-500/10">
                  <Icon className="h-4 w-4 text-purple-500" />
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

export default TechTrendsPage
