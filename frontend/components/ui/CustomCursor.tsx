"use client";

import { useEffect, useRef } from "react";

export default function CustomCursor() {
  const dotRef = useRef<HTMLDivElement>(null);
  const ringRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const dot = dotRef.current;
    const ring = ringRef.current;

    if (!dot || !ring) return;

    let mouseX = window.innerWidth / 2;
    let mouseY = window.innerHeight / 2;

    let ringX = mouseX;
    let ringY = mouseY;

    // Mouse Movement
    const handleMouseMove = (e: MouseEvent) => {
      mouseX = e.clientX;
      mouseY = e.clientY;

      dot.style.transform = `translate(${mouseX}px, ${mouseY}px)`;
    };

    window.addEventListener("mousemove", handleMouseMove);

    // Smooth Ring Animation
    let animationFrame: number;

    const animate = () => {
      ringX += (mouseX - ringX) * 0.18;
      ringY += (mouseY - ringY) * 0.18;

      ring.style.transform = `translate(${ringX}px, ${ringY}px)`;

      animationFrame = requestAnimationFrame(animate);
    };

    animate();

    // Hover Animation
    const enlarge = () => ring.classList.add("cursor-hover");
    const shrink = () => ring.classList.remove("cursor-hover");

    const clickDown = () => ring.classList.add("cursor-click");
    const clickUp = () => ring.classList.remove("cursor-click");

    const updateClickableElements = () => {
      const elements = document.querySelectorAll(
        'a, button, input, textarea, select, [role="button"], .cursor-pointer'
      );

      elements.forEach((el) => {
        el.addEventListener("mouseenter", enlarge);
        el.addEventListener("mouseleave", shrink);
      });

      return elements;
    };

    let clickableElements = updateClickableElements();

    window.addEventListener("mousedown", clickDown);
    window.addEventListener("mouseup", clickUp);

    return () => {
      cancelAnimationFrame(animationFrame);

      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("mousedown", clickDown);
      window.removeEventListener("mouseup", clickUp);

      clickableElements.forEach((el) => {
        el.removeEventListener("mouseenter", enlarge);
        el.removeEventListener("mouseleave", shrink);
      });
    };
  }, []);

  return (
    <>
      <div className="cursor-ring" ref={ringRef} />
      <div className="cursor-dot" ref={dotRef} />
    </>
  );
}