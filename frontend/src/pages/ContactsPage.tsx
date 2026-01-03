/**
 * Contacts Page - Network/relationship management placeholder
 */

import { Users, Briefcase, User, History, Bell, Clock } from "lucide-react"

const PLANNED_FEATURES = [
  {
    icon: Briefcase,
    title: "Business Contacts",
    titleKo: "사업 인맥",
    description: "Manage professional and business relationships",
  },
  {
    icon: User,
    title: "Personal Contacts",
    titleKo: "개인 인맥",
    description: "Keep track of friends and personal connections",
  },
  {
    icon: History,
    title: "Interaction History",
    titleKo: "연락 기록",
    description: "Log and review past interactions and meetings",
  },
  {
    icon: Bell,
    title: "Reminders",
    titleKo: "리마인더",
    description: "Set reminders to stay in touch with contacts",
  },
]

export function ContactsPage() {
  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-xl font-medium">Contacts</h1>
          <span className="px-2 py-0.5 text-xs rounded-full bg-amber-500/10 text-amber-500 border border-amber-500/20">
            Coming Soon
          </span>
        </div>
        <p className="text-sm text-muted-foreground">
          Manage your business and personal network relationships
        </p>
      </div>

      {/* Korean Title Card */}
      <div className="p-6 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
            <Users className="h-6 w-6 text-primary" />
          </div>
          <div>
            <h2 className="text-lg font-medium">Contact Management</h2>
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
        <Users className="h-12 w-12 mx-auto mb-4 text-muted-foreground/30" />
        <p className="text-sm text-muted-foreground mb-1">
          This module is under development
        </p>
        <p className="text-xs text-muted-foreground">
          Stay tuned for contact management and networking features
        </p>
      </div>
    </div>
  )
}

export default ContactsPage
