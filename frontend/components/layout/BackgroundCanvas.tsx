"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";

export default function BackgroundCanvas() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const canvas = canvasRef.current;

    const renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
    });

    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(
      50,
      window.innerWidth / window.innerHeight,
      1,
      1000
    );

    camera.position.z = 160;

    // --------------------------
    // PARTICLES
    // --------------------------

    const COUNT = 260;

    const positions = new Float32Array(COUNT * 3);
    const velocities: THREE.Vector3[] = [];

    for (let i = 0; i < COUNT; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 220;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 130;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 40;

      velocities.push(
        new THREE.Vector3(
          (Math.random() - 0.5) * 0.12,
          (Math.random() - 0.5) * 0.12,
          0
        )
      );
    }

    const particleGeometry = new THREE.BufferGeometry();
    particleGeometry.setAttribute(
      "position",
      new THREE.BufferAttribute(positions, 3)
    );

    const particleMaterial = new THREE.PointsMaterial({
      color: "#f4522a",
      size: 2.4,
      transparent: true,
      opacity: 0.85,
      depthWrite: false,
    });

    const particles = new THREE.Points(
      particleGeometry,
      particleMaterial
    );

    scene.add(particles);

    // --------------------------
    // CONNECTION LINES
    // --------------------------

    const MAX_CONNECTIONS = COUNT * COUNT;

    const linePositions = new Float32Array(MAX_CONNECTIONS * 3 * 2);

    const lineGeometry = new THREE.BufferGeometry();

    lineGeometry.setAttribute(
      "position",
      new THREE.BufferAttribute(linePositions, 3)
    );

    lineGeometry.setDrawRange(0, 0);

    const lineMaterial = new THREE.LineBasicMaterial({
      color: "#f4522a",
      transparent: true,
      opacity: 0.12,
      depthWrite: false,
    });

    const lines = new THREE.LineSegments(
      lineGeometry,
      lineMaterial
    );

    scene.add(lines);

    // --------------------------
    // MOUSE PARALLAX
    // --------------------------

    const mouse = {
      x: 0,
      y: 0,
    };

    const onMouseMove = (e: MouseEvent) => {
      mouse.x = (e.clientX / window.innerWidth - 0.5) * 12;
      mouse.y = -(e.clientY / window.innerHeight - 0.5) * 12;
    };

    window.addEventListener("mousemove", onMouseMove);

    // --------------------------
    // RESIZE
    // --------------------------

    const resize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();

      renderer.setSize(window.innerWidth, window.innerHeight);
    };

    resize();

    window.addEventListener("resize", resize);

    // --------------------------
    // ANIMATION
    // --------------------------

    const animate = () => {
      const pos = particleGeometry.attributes.position
        .array as Float32Array;

      let lineIndex = 0;

      for (let i = 0; i < COUNT; i++) {
        pos[i * 3] += velocities[i].x;
        pos[i * 3 + 1] += velocities[i].y;

        if (pos[i * 3] > 110 || pos[i * 3] < -110)
          velocities[i].x *= -1;

        if (pos[i * 3 + 1] > 65 || pos[i * 3 + 1] < -65)
          velocities[i].y *= -1;
      }

      for (let i = 0; i < COUNT; i++) {
        for (let j = i + 1; j < COUNT; j++) {
          const dx = pos[i * 3] - pos[j * 3];
          const dy = pos[i * 3 + 1] - pos[j * 3 + 1];

          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 22) {
            linePositions[lineIndex++] = pos[i * 3];
            linePositions[lineIndex++] = pos[i * 3 + 1];
            linePositions[lineIndex++] = pos[i * 3 + 2];

            linePositions[lineIndex++] = pos[j * 3];
            linePositions[lineIndex++] = pos[j * 3 + 1];
            linePositions[lineIndex++] = pos[j * 3 + 2];
          }
        }
      }

      lineGeometry.setDrawRange(0, lineIndex / 3);

      particleGeometry.attributes.position.needsUpdate = true;
      lineGeometry.attributes.position.needsUpdate = true;

      camera.position.x += (mouse.x - camera.position.x) * 0.03;
      camera.position.y += (mouse.y - camera.position.y) * 0.03;

      camera.lookAt(scene.position);

      renderer.render(scene, camera);

      requestAnimationFrame(animate);
    };

    animate();

    return () => {
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);

      renderer.dispose();
      particleGeometry.dispose();
      particleMaterial.dispose();
      lineGeometry.dispose();
      lineMaterial.dispose();
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 -z-10 h-full w-full pointer-events-none"
    />
  );
}