/**
 * Health Page - Physical and mental wellness placeholder
 */

import {
  Heart,
  Dumbbell,
  Brain,
  Moon,
  Smile,
  Activity,
} from "lucide-react"

interface PlannedFeature {
  icon: React.ComponentType<{ className?: string }>
  title: string
  titleKo: string
  description: string
}

const plannedFeatures: PlannedFeature[] = [
  {
    icon: Dumbbell,
    title: "Workout Tracking",
    titleKo: "운동 기록",
    description: "Log workouts, track progress, and maintain exercise routines",
  },
  {
    icon: Brain,
    title: "Meditation & Mindfulness",
    titleKo: "명상 관리",
    description: "Track meditation sessions and mindfulness practices",
  },
  {
    icon: Moon,
    title: "Sleep Tracking",
    titleKo: "수면 관리",
    description: "Monitor sleep patterns and improve rest quality",
  },
  {
    icon: Smile,
    title: "Mood Tracking",
    titleKo: "감정 기록",
    description: "Journal daily moods and identify emotional patterns",
  },
  {
    icon: Activity,
    title: "Health Metrics",
    titleKo: "건강 지표",
    description: "Track vital health metrics and wellness indicators",
  },
]

export function HealthPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2.5 rounded-xl bg-gradient-to-br from-rose-500/20 to-pink-500/20 border border-rose-500/30">
            <Heart className="h-6 w-6 text-rose-400" />
          </div>
          <div>
            <h1 className="text-xl font-medium">정신/몸 관리</h1>
            <p className="text-sm text-muted-foreground">Health & Wellness</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="flex justify-center mb-8">
        <div className="relative">
          <div className="absolute inset-0 bg-gradient-to-r from-rose-500/20 to-pink-500/20 blur-xl rounded-full animate-pulse" />
          <div className="relative px-6 py-2.5 rounded-full bg-gradient-to-r from-rose-500/10 to-pink-500/10 border border-rose-500/30">
            <span className="text-sm font-medium bg-gradient-to-r from-rose-400 to-pink-400 bg-clip-text text-transparent">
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
          몸과 마음의 건강을 통합 관리하고
          <br />
          더 나은 삶의 균형을 찾아가세요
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
              <div className="p-2 rounded-lg bg-rose-500/10 group-hover:bg-rose-500/20 transition-colors">
                <feature.icon className="h-4 w-4 text-rose-400" />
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

export default HealthPage
