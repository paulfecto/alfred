/**
 * Alfred - Your Personal Finance Assistant
 * Notion-style dark theme
 */

import { useState, useEffect, useCallback } from "react"
import { Routes, Route, useNavigate, useLocation, Navigate } from "react-router-dom"
import { Header } from "@/components/layout/Header"
import { Sidebar } from "@/components/layout/Sidebar"
import { Dashboard } from "@/pages/Dashboard"
import { CardsPage } from "@/pages/CardsPage"
import { ComparePage } from "@/pages/ComparePage"
import { RecommendPage } from "@/pages/RecommendPage"
import { ExpensePage } from "@/pages/ExpensePage"
import { SettingsPage } from "@/pages/SettingsPage"
import { InvestmentsPage } from "@/pages/InvestmentsPage"
import { HealthPage } from "@/pages/HealthPage"
import { FamilyTimePage } from "@/pages/FamilyTimePage"
import { CardManagementPage } from "@/pages/CardManagementPage"
import { EmailPage } from "@/pages/EmailPage"
import { MessagesPage } from "@/pages/MessagesPage"
import { NotesPage } from "@/pages/NotesPage"
import { NewsPage } from "@/pages/NewsPage"
import { TechTrendsPage } from "@/pages/TechTrendsPage"
import { RealEstatePage } from "@/pages/RealEstatePage"
import { FilesPage } from "@/pages/FilesPage"
import { ContactsPage } from "@/pages/ContactsPage"
import { ReadingPage } from "@/pages/ReadingPage"

function App() {
  const navigate = useNavigate()
  const location = useLocation()

  // Dark mode - default to dark
  const [darkMode, setDarkMode] = useState(() => {
    if (typeof window !== "undefined") {
      const stored = localStorage.getItem("theme")
      if (stored) return stored === "dark"
      return true
    }
    return true
  })

  // Mobile sidebar state
  const [sidebarOpen, setSidebarOpen] = useState(false)

  // Apply dark mode
  useEffect(() => {
    const root = document.documentElement
    if (darkMode) {
      root.classList.add("dark")
      localStorage.setItem("theme", "dark")
    } else {
      root.classList.remove("dark")
      localStorage.setItem("theme", "light")
    }
  }, [darkMode])

  // Navigation handler that closes sidebar (mobile)
  const handleNavigate = useCallback(
    (path: string) => {
      navigate(path)
      setSidebarOpen(false) // Close sidebar on navigation
    },
    [navigate]
  )

  // Handle escape key to close sidebar
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && sidebarOpen) {
        setSidebarOpen(false)
      }
    }
    window.addEventListener("keydown", handleKeyDown)
    return () => window.removeEventListener("keydown", handleKeyDown)
  }, [sidebarOpen])

  const toggleDarkMode = useCallback(() => {
    setDarkMode((prev) => !prev)
  }, [])

  return (
    <div className="h-screen flex flex-col bg-background text-foreground overflow-hidden">
      {/* Header - fixed at top */}
      <Header
        darkMode={darkMode}
        onToggleDarkMode={toggleDarkMode}
        sidebarOpen={sidebarOpen}
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
      />

      {/* Main layout container - takes remaining height */}
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar - tablet/desktop (visible on md+ i.e. 768px+) */}
        {/* Fixed position sidebar that stays in place while content scrolls */}
        <aside className="hidden md:flex md:flex-col w-52 lg:w-56 shrink-0 border-r border-border/50 overflow-y-auto">
          <Sidebar currentPath={location.pathname} onNavigate={handleNavigate} />
        </aside>

        {/* Sidebar - mobile overlay (visible below md i.e. <768px) */}
        <>
          {/* Backdrop */}
          <div
            className={`fixed inset-0 z-40 bg-background/80 backdrop-blur-sm md:hidden transition-opacity duration-200 ${
              sidebarOpen ? "opacity-100" : "opacity-0 pointer-events-none"
            }`}
            onClick={() => setSidebarOpen(false)}
            aria-hidden="true"
          />
          {/* Sidebar panel - pt-12 for mobile header (3rem) */}
          <aside
            className={`fixed inset-y-0 left-0 z-50 w-72 bg-background shadow-xl md:hidden transition-transform duration-200 ease-in-out ${
              sidebarOpen ? "translate-x-0" : "-translate-x-full"
            }`}
          >
            <div className="h-full pt-12 overflow-y-auto safe-area-inset-top">
              <Sidebar currentPath={location.pathname} onNavigate={handleNavigate} />
            </div>
          </aside>
        </>

        {/* Main content - scrollable, uses full available width */}
        <main className="flex-1 min-w-0 overflow-y-auto">
          <div className="p-4 md:p-6 lg:p-8 w-full">
            <Routes>
              {/* Dashboard - Card Rankings (home page) */}
              <Route path="/" element={<Dashboard />} />

              {/* Expense Analysis Module */}
              <Route path="/expenses" element={<ExpensePage />} />
              <Route path="/expenses/cards" element={<CardsPage />} />
              <Route path="/expenses/compare" element={<ComparePage />} />
              <Route path="/expenses/recommend" element={<RecommendPage />} />

              {/* Card Management */}
              <Route path="/cards" element={<CardManagementPage />} />

              {/* Communication */}
              <Route path="/email" element={<EmailPage />} />
              <Route path="/messages" element={<MessagesPage />} />
              <Route path="/notes" element={<NotesPage />} />

              {/* Information */}
              <Route path="/news" element={<NewsPage />} />
              <Route path="/tech" element={<TechTrendsPage />} />

              {/* Life Management */}
              <Route path="/realestate" element={<RealEstatePage />} />
              <Route path="/files" element={<FilesPage />} />
              <Route path="/contacts" element={<ContactsPage />} />
              <Route path="/reading" element={<ReadingPage />} />
              <Route path="/investments" element={<InvestmentsPage />} />
              <Route path="/health" element={<HealthPage />} />
              <Route path="/family" element={<FamilyTimePage />} />

              {/* Settings */}
              <Route path="/settings" element={<SettingsPage />} />

              {/* Fallback - redirect to home dashboard */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </div>
        </main>
      </div>
    </div>
  )
}

export default App
