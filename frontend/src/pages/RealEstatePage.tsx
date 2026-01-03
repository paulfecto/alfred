/**
 * Real Estate Page - Property tracking placeholder
 */

import { Building2, TrendingUp, Heart, BarChart3, Clock } from "lucide-react"

const PLANNED_FEATURES = [
  {
    icon: Building2,
    title: "Property Listings",
    titleKo: "매물 리스트",
    description: "Browse and track properties you're interested in",
  },
  {
    icon: TrendingUp,
    title: "Price Tracking",
    titleKo: "가격 추적",
    description: "Monitor price changes over time",
  },
  {
    icon: Heart,
    title: "Favorites",
    titleKo: "관심 매물",
    description: "Save and organize your favorite properties",
  },
  {
    icon: BarChart3,
    title: "Market Trends",
    titleKo: "시장 동향",
    description: "Analyze local market trends and statistics",
  },
]

export function RealEstatePage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-xl font-medium">Real Estate</h1>
          <span className="px-2 py-0.5 text-xs rounded-full bg-amber-500/10 text-amber-500 border border-amber-500/20">
            Coming Soon
          </span>
        </div>
        <p className="text-sm text-muted-foreground">
          Track properties and monitor real estate market trends
        </p>
      </div>

      {/* Korean Title Card */}
      <div className="p-6 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
            <Building2 className="h-6 w-6 text-primary" />
          </div>
          <div>
            <h2 className="text-lg font-medium">Real Estate Tracking</h2>
            <p className="text-2xl font-semibold text-muted-foreground mt-1">
              Coming Soon
            </p>
          </div>
        </div>
      </div>

      {/* Planned Features */}
      <div className="p-4 rounded-lg bg-card border border-border/50">
        <h3 className="text-sm font-medium mb-4 flex items-center gap-2">
          <Clock className="h-4 w-4 text-muted-foreground" />
          Planned Features
        </h3>
        <div className="grid gap-4 sm:grid-cols-2">
          {PLANNED_FEATURES.map((feature) => (
            <div
              key={feature.title}
              className="p-4 rounded-lg bg-secondary/30 border border-border/30"
            >
              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-md bg-primary/10 flex items-center justify-center shrink-0">
                  <feature.icon className="h-4 w-4 text-primary" />
                </div>
                <div>
                  <p className="text-sm font-medium">{feature.title}</p>
                  <p className="text-xs text-muted-foreground mt-0.5">
                    {feature.titleKo}
                  </p>
                  <p className="text-xs text-muted-foreground mt-2">
                    {feature.description}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Empty State */}
      <div className="text-center py-12 mt-6">
        <Building2 className="h-12 w-12 mx-auto mb-4 text-muted-foreground/30" />
        <p className="text-sm text-muted-foreground mb-1">
          This module is under development
        </p>
        <p className="text-xs text-muted-foreground">
          Stay tuned for property tracking and market analysis features
        </p>
      </div>
    </div>
  )
}

export default RealEstatePage
