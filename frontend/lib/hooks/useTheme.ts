"use client";

import { useEffect, useState } from "react";

type Theme = "light" | "dark";

export function useTheme() {
  const [theme, setTheme] = useState<Theme>("light");

  useEffect(() => {
    const saved =
      (localStorage.getItem("theme") as Theme) || "light";

    setTheme(saved);

    document.documentElement.setAttribute(
      "data-theme",
      saved
    );
  }, []);

  function toggleTheme() {
    const next = theme === "light" ? "dark" : "light";

    setTheme(next);

    localStorage.setItem("theme", next);

    document.documentElement.setAttribute(
      "data-theme",
      next
    );
  }

  return {
    theme,
    toggleTheme,
  };
}