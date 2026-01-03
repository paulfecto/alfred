/**
 * Investments Page - Portfolio tracking placeholder
 */

import {
  TrendingUp,
  LineChart,
  Bitcoin,
  BarChart3,
  Bell,
  PiggyBank,
} from "lucide-react"

interface PlannedFeature {
  icon: React.ComponentType<{ className?: string }>
  title: string
  titleKo: string
  description: string
}

const plannedFeatures: PlannedFeature[] = [
  {
    icon: LineChart,
    title: "Portfolio Overview",
    titleKo: "포트폴리오 현황",
    description: "View your complete investment portfolio with real-time valuations",
  },
  {
    icon: TrendingUp,
    title: "Stock Tracking",
    titleKo: "주식 추적",
    description: "Track Korean and US stocks with price alerts and performance metrics",
  },
  {
    icon: Bitcoin,
    title: "Crypto Tracking",
    titleKo: "코인 추적",
    description: "Monitor cryptocurrency holdings across multiple exchanges",
  },
  {
    icon: BarChart3,
    title: "Performance Charts",
    titleKo: "수익률 차트",
    description: "Visualize portfolio performance over time with detailed analytics",
  },
  {
    icon: Bell,
    title: "Price Alerts",
    titleKo: "가격 알림",
    description: "Set custom alerts for price movements and portfolio milestones",
  },
]

export function InvestmentsPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2.5 rounded-xl bg-gradient-to-br from-emerald-500/20 to-teal-500/20 border border-emerald-500/30">
            <PiggyBank className="h-6 w-6 text-emerald-400" />
          </div>
          <div>
            <h1 className="text-xl font-medium">투자</h1>
            <p className="text-sm text-muted-foreground">Investments</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="flex justify-center mb-8">
        <div className="relative">
          <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/20 to-teal-500/20 blur-xl rounded-full animate-pulse" />
          <div className="relative px-6 py-2.5 rounded-full bg-gradient-to-r from-emerald-500/10 to-teal-500/10 border border-emerald-500/30">
            <span className="text-sm font-medium bg-gradient-to-r from-emerald-400 to-teal-400 bg-clip-text text-transparent">
              Coming Soon
            </span>
            <span className="mx-2 text-muted-foreground/50">|</span>
            <span className="text-sm text-muted-foreground">준비 중</span>
          </div>
        </div>
      </div>

      {/* Description */}
      <div className="text-center mb-10">
        <p className="text-muted-foreground text-sm leading-relaxed max-w-md mx-auto">
          주식, 코인 등 투자 자산을 한곳에서 관리하고
          <br />
          수익률과 포트폴리오 분석을 제공합니다
        </p>
      </div>

      {/* Planned Features */}
      <div className="p-5 rounded-xl bg-card border border-border/50">
        <h2 className="text-sm font-medium mb-4 text-muted-foreground">
          Planned Features
        </h2>
        <div className="space-y-3">
          {plannedFeatures.map((feature, index) => (
            <div
              key={index}
              className="flex items-start gap-4 p-4 rounded-lg bg-secondary/30 border border-border/30 transition-all hover:bg-secondary/50 hover:border-border/50 group"
            >
              <div className="p-2 rounded-lg bg-emerald-500/10 group-hover:bg-emerald-500/20 transition-colors">
                <feature.icon className="h-4 w-4 text-emerald-400" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="text-sm font-medium">{feature.titleKo}</span>
                  <span className="text-xs text-muted-foreground">
                    {feature.title}
                  </span>
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">
                  {feature.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Footer Note */}
      <div className="mt-6 text-center">
        <p className="text-xs text-muted-foreground/60">
          This module is under active development
        </p>
      </div>
    </div>
  )
}

export default InvestmentsPage
