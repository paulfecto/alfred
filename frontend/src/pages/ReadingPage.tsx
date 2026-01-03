/**
 * Reading Page - Book reading tracker placeholder
 */

import { BookOpen, ListChecks, BarChart2, Sparkles, StickyNote, Clock } from "lucide-react"

const PLANNED_FEATURES = [
  {
    icon: ListChecks,
    title: "Reading List",
    titleKo: "읽을 책 목록",
    description: "Organize books you want to read",
  },
  {
    icon: BarChart2,
    title: "Progress Tracking",
    titleKo: "진행률 추적",
    description: "Track your reading progress and statistics",
  },
  {
    icon: StickyNote,
    title: "Notes & Highlights",
    titleKo: "메모 & 하이라이트",
    description: "Save notes and highlights from your reading",
  },
  {
    icon: Sparkles,
    title: "Recommendations",
    titleKo: "추천 도서",
    description: "Get personalized book recommendations",
  },
]

export function ReadingPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-xl font-medium">Reading</h1>
          <span className="px-2 py-0.5 text-xs rounded-full bg-amber-500/10 text-amber-500 border border-amber-500/20">
            Coming Soon
          </span>
        </div>
        <p className="text-sm text-muted-foreground">
          Track your reading progress and discover new books
        </p>
      </div>

      {/* Korean Title Card */}
      <div className="p-6 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
            <BookOpen className="h-6 w-6 text-primary" />
          </div>
          <div>
            <h2 className="text-lg font-medium">Reading Tracker</h2>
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
        <BookOpen className="h-12 w-12 mx-auto mb-4 text-muted-foreground/30" />
        <p className="text-sm text-muted-foreground mb-1">
          This module is under development
        </p>
        <p className="text-xs text-muted-foreground">
          Stay tuned for reading tracking and book management features
        </p>
      </div>
    </div>
  )
}

export default ReadingPage
