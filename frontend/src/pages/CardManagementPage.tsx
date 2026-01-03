/**
 * Card Management Page - Placeholder for card wallet management
 */

import { CreditCard, Plus, Trash2, Settings, BarChart3 } from "lucide-react"

const PLANNED_FEATURES = [
  { icon: Plus, title: "카드 등록", description: "보유 카드를 등록하고 관리합니다" },
  { icon: Settings, title: "혜택 설정", description: "카드별 혜택 한도와 조건을 설정합니다" },
  { icon: BarChart3, title: "사용 현황", description: "카드별 사용 금액과 혜택 달성률을 확인합니다" },
  { icon: Trash2, title: "카드 정리", description: "사용하지 않는 카드를 정리합니다" },
]

export function CardManagementPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-primary/10">
            <CreditCard className="h-6 w-6 text-primary" />
          </div>
          <div>
            <h1 className="text-xl font-medium">카드 관리</h1>
            <p className="text-sm text-muted-foreground">Card Management</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-center py-8">
          <div className="text-center">
            <span className="inline-block px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium mb-4">
              준비 중 · Coming Soon
            </span>
            <p className="text-sm text-muted-foreground max-w-md">
              보유 카드를 등록하고 각 카드의 혜택 현황을 한눈에 관리할 수 있습니다.
              카드별 사용 한도와 달성률을 추적하여 최적의 카드 사용을 돕습니다.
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
                <div className="p-2 rounded-md bg-muted/50">
                  <Icon className="h-4 w-4 text-muted-foreground" />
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

export default CardManagementPage
