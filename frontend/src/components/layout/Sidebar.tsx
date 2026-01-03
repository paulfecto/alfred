/**
 * Sidebar - Navigation with collapsible submenus
 */

import { useState } from "react"
import {
  LayoutDashboard,
  CreditCard,
  GitCompare,
  Sparkles,
  Settings,
  BarChart3,
  ChevronDown,
  Mail,
  MessageSquare,
  StickyNote,
  Newspaper,
  TrendingUp,
  Home,
  FolderOpen,
  Users,
  BookOpen,
  PiggyBank,
  Heart,
  Clock,
  Wallet,
} from "lucide-react"

interface NavItem {
  icon: React.ComponentType<{ className?: string }>
  label: string
  labelEn: string
  href: string
}

interface NavSection {
  icon: React.ComponentType<{ className?: string }>
  label: string
  labelEn: string
  href?: string
  children?: NavItem[]
  defaultExpanded?: boolean
}

const navSections: NavSection[] = [
  {
    icon: Wallet,
    label: "소비분석",
    labelEn: "Expense Analysis",
    defaultExpanded: true,
    children: [
      { icon: LayoutDashboard, label: "대시보드", labelEn: "Dashboard", href: "/" },
      { icon: BarChart3, label: "소비 분석", labelEn: "Analysis", href: "/expenses" },
      { icon: CreditCard, label: "카드 목록", labelEn: "Card List", href: "/expenses/cards" },
      { icon: GitCompare, label: "카드 비교", labelEn: "Compare", href: "/expenses/compare" },
      { icon: Sparkles, label: "추천", labelEn: "Recommendations", href: "/expenses/recommend" },
    ],
  },
  {
    icon: CreditCard,
    label: "카드관리",
    labelEn: "Card Management",
    href: "/cards",
  },
  {
    icon: Mail,
    label: "이메일 관리",
    labelEn: "Email",
    href: "/email",
  },
  {
    icon: MessageSquare,
    label: "문자 관리",
    labelEn: "Messages",
    href: "/messages",
  },
  {
    icon: StickyNote,
    label: "노트 관리",
    labelEn: "Notes",
    href: "/notes",
  },
  {
    icon: Newspaper,
    label: "뉴스 관리",
    labelEn: "News",
    href: "/news",
  },
  {
    icon: TrendingUp,
    label: "기술 동향",
    labelEn: "Tech Trends",
    href: "/tech",
  },
  {
    icon: Home,
    label: "부동산",
    labelEn: "Real Estate",
    href: "/realestate",
  },
  {
    icon: FolderOpen,
    label: "파일 관리",
    labelEn: "Files",
    href: "/files",
  },
  {
    icon: Users,
    label: "인맥 관리",
    labelEn: "Contacts",
    href: "/contacts",
  },
  {
    icon: BookOpen,
    label: "독서",
    labelEn: "Reading",
    href: "/reading",
  },
  {
    icon: PiggyBank,
    label: "투자",
    labelEn: "Investments",
    href: "/investments",
  },
  {
    icon: Heart,
    label: "건강",
    labelEn: "Health",
    href: "/health",
  },
  {
    icon: Clock,
    label: "가족/시간",
    labelEn: "Family & Time",
    href: "/family",
  },
]

interface SidebarProps {
  currentPath?: string
  onNavigate?: (path: string) => void
}

export function Sidebar({ currentPath = "/", onNavigate }: SidebarProps) {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(() => {
    const initial = new Set<string>()
    navSections.forEach((section) => {
      if (section.defaultExpanded && section.children) {
        initial.add(section.label)
      }
    })
    return initial
  })

  const handleNavigate = (path: string) => {
    onNavigate?.(path)
  }

  const toggleSection = (label: string) => {
    setExpandedSections((prev) => {
      const next = new Set(prev)
      if (next.has(label)) {
        next.delete(label)
      } else {
        next.add(label)
      }
      return next
    })
  }

  const isPathActive = (href: string) => {
    // Exact match only - no prefix matching to avoid multiple items being active
    return href === currentPath
  }

  const isSectionActive = (section: NavSection) => {
    if (section.href && isPathActive(section.href)) return true
    if (section.children) {
      // Check if current path matches any child exactly OR starts with a child's path
      // This highlights the parent section when any child route is active
      return section.children.some((child) =>
        child.href === currentPath ||
        (child.href !== "/" && currentPath.startsWith(child.href + "/"))
      )
    }
    return false
  }

  const NavButton = ({
    item,
    isSubmenu = false,
  }: {
    item: NavItem
    isSubmenu?: boolean
  }) => {
    const isActive = isPathActive(item.href)

    // Mobile: min-h-[44px] for touch targets, desktop: py-1.5
    const baseClasses = `w-full flex items-center gap-2.5 sm:gap-2 px-3 sm:px-2 min-h-[44px] sm:min-h-0 sm:py-1.5 rounded-md text-sm transition-colors ${
      isSubmenu ? "pl-9 sm:pl-8" : ""
    }`
    const activeClasses = isActive
      ? "bg-primary/20 text-primary border-l-2 border-primary font-medium"
      : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground active:bg-secondary/70"

    return (
      <button
        onClick={() => handleNavigate(item.href)}
        className={`${baseClasses} ${activeClasses} group`}
        title={item.labelEn}
      >
        <item.icon className={`h-5 w-5 sm:h-4 sm:w-4 shrink-0 ${isActive ? "text-primary" : ""}`} />
        <span className="truncate flex-1 text-left">{item.label}</span>
      </button>
    )
  }

  const SectionHeader = ({ section }: { section: NavSection }) => {
    const hasChildren = section.children && section.children.length > 0
    const isExpanded = expandedSections.has(section.label)
    const isActive = isSectionActive(section)

    // Mobile: min-h-[44px] for touch targets, desktop: py-1.5
    const baseClasses =
      "w-full flex items-center gap-2.5 sm:gap-2 px-3 sm:px-2 min-h-[44px] sm:min-h-0 sm:py-1.5 rounded-md text-sm transition-colors"

    // For parent sections with children, use subtle highlight when any child is active
    const parentActiveClasses = isActive && hasChildren
      ? "bg-secondary/50 text-foreground"
      : ""

    // For leaf items (no children), use strong highlight when directly active
    const leafActiveClasses = isActive && !hasChildren
      ? "bg-primary/20 text-primary border-l-2 border-primary font-medium"
      : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground active:bg-secondary/70"

    if (hasChildren) {
      return (
        <button
          onClick={() => toggleSection(section.label)}
          className={`${baseClasses} ${parentActiveClasses || "text-muted-foreground hover:bg-secondary/50 hover:text-foreground active:bg-secondary/70"} group`}
          title={section.labelEn}
        >
          <section.icon className={`h-5 w-5 sm:h-4 sm:w-4 shrink-0 ${isActive ? "text-primary" : ""}`} />
          <span className="truncate flex-1 text-left font-medium">{section.label}</span>
          <ChevronDown
            className={`h-5 w-5 sm:h-4 sm:w-4 shrink-0 transition-transform duration-200 ${
              isExpanded ? "rotate-180" : ""
            }`}
          />
        </button>
      )
    }

    return (
      <button
        onClick={() => section.href && handleNavigate(section.href)}
        className={`${baseClasses} ${leafActiveClasses} group`}
        title={section.labelEn}
      >
        <section.icon className={`h-5 w-5 sm:h-4 sm:w-4 shrink-0 ${isActive ? "text-primary" : ""}`} />
        <span className="truncate flex-1 text-left">{section.label}</span>
      </button>
    )
  }

  const isSettingsActive = currentPath === "/settings"
  // Mobile: min-h-[44px] for touch targets, desktop: py-1.5
  const settingsBaseClasses =
    "w-full flex items-center gap-2.5 sm:gap-2 px-3 sm:px-2 min-h-[44px] sm:min-h-0 sm:py-1.5 rounded-md text-sm transition-colors"
  const settingsActiveClasses = isSettingsActive
    ? "bg-primary/20 text-primary border-l-2 border-primary font-medium"
    : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground active:bg-secondary/70"

  return (
    <div className="flex h-full w-full flex-col bg-background">
      <div className="flex-1 overflow-auto py-3 sm:py-3 px-3 sm:px-3">
        <div className="space-y-0.5 sm:space-y-0.5">
          {navSections.map((section) => (
            <div key={section.label}>
              <SectionHeader section={section} />
              {section.children && (
                <div
                  className={`overflow-hidden transition-all duration-200 ease-in-out ${
                    expandedSections.has(section.label)
                      ? "max-h-[500px] opacity-100"
                      : "max-h-0 opacity-0"
                  }`}
                >
                  <div className="mt-0.5 space-y-0.5">
                    {section.children.map((item) => (
                      <NavButton key={item.href} item={item} isSubmenu />
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="border-t border-border/50 p-3 sm:p-3 safe-area-inset-bottom">
        <button
          onClick={() => handleNavigate("/settings")}
          className={`${settingsBaseClasses} ${settingsActiveClasses}`}
          title="Settings"
        >
          <Settings className={`h-5 w-5 sm:h-4 sm:w-4 shrink-0 ${isSettingsActive ? "text-primary" : ""}`} />
          <span>설정</span>
        </button>
      </div>
    </div>
  )
}
