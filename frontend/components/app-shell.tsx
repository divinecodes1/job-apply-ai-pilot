"use client";

import {
  BriefcaseBusiness,
  ClipboardCheck,
  Compass,
  FileText,
  Gauge,
  ListChecks,
  LogOut,
  Mail,
  Plane,
  Send,
  ScrollText,
  UserRound,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken } from "@/lib/api";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: Gauge },
  { href: "/discovery", label: "Discovery", icon: Compass },
  { href: "/jobs", label: "Jobs", icon: BriefcaseBusiness },
  { href: "/applications", label: "Applications", icon: ClipboardCheck },
  { href: "/documents", label: "Documents", icon: FileText },
  { href: "/automation", label: "Automation", icon: Send },
  { href: "/follow-ups", label: "Follow-ups", icon: Mail },
  { href: "/tracker", label: "Tracker", icon: ListChecks },
  { href: "/audit", label: "Audit", icon: ScrollText },
];

export function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link className="brand" href="/dashboard">
          <span className="brand-mark">
            <Plane size={19} />
          </span>
          <span>ApplyPilot AI</span>
        </Link>
        <nav className="nav" aria-label="Primary">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;

            return (
              <Link
                className={`nav-link ${active ? "active" : ""}`}
                href={item.href}
                key={item.href}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>
      <main className="main">
        <header className="topbar">
          <div>
            <h1>{title}</h1>
            {subtitle ? <p>{subtitle}</p> : null}
          </div>
          <div className="toolbar">
            <Link className="button secondary" href="/login">
              <UserRound size={17} />
              Account
            </Link>
            <button
              className="button icon secondary"
              title="Sign out"
              type="button"
              onClick={() => {
                clearToken();
                router.push("/login");
              }}
            >
              <LogOut size={17} />
            </button>
          </div>
        </header>
        <div className="content">{children}</div>
      </main>
    </div>
  );
}
