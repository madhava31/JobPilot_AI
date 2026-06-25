"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/", label: "Home" },
  { href: "/upload", label: "Upload" },
  { href: "/results", label: "Results" },
  { href: "/jobs", label: "Jobs" },
  { href: "/architecture", label: "Architecture" },
];

export default function Navbar() {
  const pathname = usePathname();

  return (
    <header className="navbar">
      <Link href="/" className="brand">
        <span className="brand-mark">JP</span>
        <span>
          <strong>JobPilot AI</strong>
          <small>Your Career. Powered by MCP.</small>
        </span>
      </Link>
      <nav className="nav-links" aria-label="Primary">
        {links.map((link) => {
          const active = pathname === link.href || (link.href !== "/" && pathname.startsWith(`${link.href}/`));
          return (
            <Link
              key={link.href}
              href={link.href}
              className={active ? "nav-link active" : "nav-link"}
            >
              {link.label}
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
