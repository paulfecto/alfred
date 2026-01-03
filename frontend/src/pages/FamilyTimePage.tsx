/**
 * Family Time Page - Family and time management placeholder
 */

import {
  Calendar,
  Users,
  Target,
  Camera,
  Heart,
} from "lucide-react"

interface PlannedFeature {
  icon: React.ComponentType<{ className?: string }>
  title: string
  titleKo: string
  description: string
}

const plannedFeatures: PlannedFeature[] = [
  {
    icon: Calendar,
    title: "Family Calendar",
    titleKo: "가족 일정",
    description: "Shared calendar for family events, appointments, and activities",
  },
  {
    icon: Heart,
    title: "Quality Time Tracking",
    titleKo: "함께한 시간",
    description: "Track and optimize meaningful time spent with family members",
  },
  {
    icon: Target,
    title: "Family Goals",
    titleKo: "가족 목표",
    description: "Set and achieve goals together as a family unit",
  },
  {
    icon: Camera,
    title: "Memories & Moments",
    titleKo: "추억 기록",
    description: "Capture and organize precious family memories",
  },
]

export function FamilyTimePage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2.5 rounded-xl bg-gradient-to-br from-violet-500/20 to-purple-500/20 border border-violet-500/30">
            <Users className="h-6 w-6 text-violet-400" />
          </div>
          <div>
            <h1 className="text-xl font-medium">가족과 시간 관리</h1>
            <p className="text-sm text-muted-foreground">Family & Time</p>
          </div>
        </div>
      </div>

      {/* Coming Soon Badge */}
      <div className="flex justify-center mb-8">
        <div className="relative">
          <div className="absolute inset-0 bg-gradient-to-r from-violet-500/20 to-purple-500/20 blur-xl rounded-full animate-pulse" />
          <div className="relative px-6 py-2.5 rounded-full bg-gradient-to-r from-violet-500/10 to-purple-500/10 border border-violet-500/30">
            <span className="text-sm font-medium bg-gradient-to-r from-violet-400 to-purple-400 bg-clip-text text-transparent">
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
          소중한 가족과의 시간을 계획하고
          <br />
          함께하는 순간들을 기록해보세요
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
              <div className="p-2 rounded-lg bg-violet-500/10 group-hover:bg-violet-500/20 transition-colors">
                <feature.icon className="h-4 w-4 text-violet-400" />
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

export default FamilyTimePage
