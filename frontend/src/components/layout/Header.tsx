/**
 * Notion-style Header - Minimal, clean with responsive hamburger menu
 */

import { Moon, Sun, Menu, X } from "lucide-react"

interface HeaderProps {
  darkMode: boolean
  onToggleDarkMode: () => void
  sidebarOpen?: boolean
  onToggleSidebar?: () => void
}

export function Header({ darkMode, onToggleDarkMode, sidebarOpen, onToggleSidebar }: HeaderProps) {
  return (
    <header className="z-50 w-full h-12 sm:h-11 shrink-0 border-b border-border/50 bg-background safe-area-inset-top">
      <div className="h-full px-2 sm:px-4 flex items-center justify-between">
        {/* Left side - Hamburger + Logo */}
        <div className="flex items-center gap-1 sm:gap-3">
          {/* Hamburger menu - visible on mobile only (below md/768px), 44px touch target */}
          {onToggleSidebar && (
            <button
              onClick={onToggleSidebar}
              className="flex items-center justify-center w-11 h-11 -ml-1 rounded-md text-muted-foreground hover:bg-secondary hover:text-foreground active:bg-secondary/80 transition-colors md:hidden"
              aria-label={sidebarOpen ? "메뉴 닫기" : "메뉴 열기"}
              aria-expanded={sidebarOpen}
            >
              {sidebarOpen ? (
                <X className="h-6 w-6" />
              ) : (
                <Menu className="h-6 w-6" />
              )}
            </button>
          )}

          {/* Logo */}
          <div className="flex items-center gap-2">
            <span className="text-base sm:text-base font-semibold tracking-tight">Alfred</span>
            <span className="text-xs text-muted-foreground hidden md:inline">Your Personal Assistant</span>
          </div>
        </div>

        {/* Right side */}
        <div className="flex items-center gap-1 sm:gap-2">
          {/* Theme Toggle - 44px touch target on mobile */}
          <button
            onClick={onToggleDarkMode}
            className="flex items-center justify-center w-11 h-11 sm:w-9 sm:h-9 rounded-md text-muted-foreground hover:bg-secondary hover:text-foreground active:bg-secondary/80 transition-colors"
            aria-label={darkMode ? "라이트 모드" : "다크 모드"}
          >
            {darkMode ? (
              <Sun className="h-5 w-5 sm:h-4 sm:w-4" />
            ) : (
              <Moon className="h-5 w-5 sm:h-4 sm:w-4" />
            )}
          </button>
        </div>
      </div>
    </header>
  )
}
