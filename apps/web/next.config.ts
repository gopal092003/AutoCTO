import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,

  poweredByHeader: false,

  compress: true,

  productionBrowserSourceMaps: false,

  experimental: {
    serverActions: {
      bodySizeLimit: "10mb"
    },

    typedRoutes: true
  },

  eslint: {
    ignoreDuringBuilds: false
  },

  typescript: {
    ignoreBuildErrors: false
  },

  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "**"
      }
    ]
  },

  headers: async () => {
    return [
      {
        source: "/(.*)",

        headers: [
          {
            key: "X-Frame-Options",
            value: "DENY"
          },

          {
            key: "X-Content-Type-Options",
            value: "nosniff"
          },

          {
            key: "Referrer-Policy",
            value: "strict-origin-when-cross-origin"
          },

          {
            key: "Permissions-Policy",
            value:
              "camera=(), microphone=(), geolocation=(), interest-cohort=()"
          },

          {
            key: "X-DNS-Prefetch-Control",
            value: "off"
          },

          {
            key: "X-Download-Options",
            value: "noopen"
          },

          {
            key: "X-Permitted-Cross-Domain-Policies",
            value: "none"
          },

          {
            key: "Cross-Origin-Embedder-Policy",
            value: "require-corp"
          },

          {
            key: "Cross-Origin-Opener-Policy",
            value: "same-origin"
          },

          {
            key: "Cross-Origin-Resource-Policy",
            value: "same-origin"
          },

          {
            key: "Content-Security-Policy",
            value: [
              "default-src 'self'",
              "base-uri 'self'",
              "form-action 'self'",
              "frame-ancestors 'none'",
              "object-src 'none'",
              "img-src 'self' data: blob: https:",
              "font-src 'self' https: data:",
              "style-src 'self' 'unsafe-inline' https:",
              "script-src 'self' 'unsafe-eval' 'unsafe-inline'",
              "connect-src 'self' ws: wss: https:",
              "worker-src 'self' blob:",
              "media-src 'self'",
              "manifest-src 'self'"
            ].join("; ")
          }
        ]
      }
    ];
  },

  webpack: (configuration, { dev, isServer }) => {
    configuration.resolve.fallback = {
      ...configuration.resolve.fallback,

      fs: false,
      net: false,
      tls: false
    };

    if (!dev && !isServer) {
      configuration.optimization.splitChunks = {
        chunks: "all"
      };
    }

    return configuration;
  }
};

export default nextConfig;