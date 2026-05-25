terraform {
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 4.40"
    }
  }
}

provider "cloudflare" {
  api_token =
    var.cloudflare_api_token
}

data "cloudflare_zone" "primary" {
  name =
    var.cloudflare_zone
}

resource "cloudflare_zone_settings_override" "autocto_security" {
  zone_id =
    data.cloudflare_zone.primary.id

  settings {
    always_use_https =
      "on"

    automatic_https_rewrites =
      "on"

    brotli =
      "on"

    http3 =
      "on"

    ipv6 =
      "on"

    min_tls_version =
      "1.2"

    opportunistic_encryption =
      "on"

    security_level =
      "high"

    ssl =
      "strict"

    tls_1_3 =
      "on"

    websockets =
      "on"

    zero_rtt =
      "on"

    browser_check =
      "on"

    challenge_ttl =
      1800

    waf =
      "on"
  }
}

resource "cloudflare_record" "root_domain" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "@"

  type =
    "CNAME"

  value =
    "cname.vercel-dns.com"

  proxied =
    true

  ttl =
    1
}

resource "cloudflare_record" "preview_domain" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "preview"

  type =
    "CNAME"

  value =
    "cname.vercel-dns.com"

  proxied =
    true

  ttl =
    1
}

resource "cloudflare_record" "api_domain" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "api"

  type =
    "CNAME"

  value =
    var.api_origin_domain

  proxied =
    true

  ttl =
    1
}

resource "cloudflare_record" "ws_domain" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "ws"

  type =
    "CNAME"

  value =
    var.websocket_origin_domain

  proxied =
    true

  ttl =
    1
}

resource "cloudflare_ruleset" "security_headers" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "autocto-security-headers"

  description =
    "Enterprise-safe governance runtime security headers"

  kind =
    "zone"

  phase =
    "http_response_headers_transform"

  rules {
    enabled =
      true

    action =
      "rewrite"

    expression =
      "http.host contains \"${var.cloudflare_zone}\""

    action_parameters {
      headers {
        name =
          "X-Frame-Options"

        operation =
          "set"

        value =
          "DENY"
      }

      headers {
        name =
          "X-Content-Type-Options"

        operation =
          "set"

        value =
          "nosniff"
      }

      headers {
        name =
          "Referrer-Policy"

        operation =
          "set"

        value =
          "strict-origin-when-cross-origin"
      }

      headers {
        name =
          "Permissions-Policy"

        operation =
          "set"

        value =
          "camera=(), microphone=(), geolocation=()"
      }

      headers {
        name =
          "Strict-Transport-Security"

        operation =
          "set"

        value =
          "max-age=31536000; includeSubDomains; preload"
      }

      headers {
        name =
          "Content-Security-Policy"

        operation =
          "set"

        value =
          "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; connect-src 'self' https: wss:; font-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
      }
    }
  }
}

resource "cloudflare_ruleset" "api_rate_limiting" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "autocto-api-rate-limits"

  description =
    "Deterministic orchestration API protection"

  kind =
    "zone"

  phase =
    "http_ratelimit"

  rules {
    enabled =
      true

    action =
      "block"

    expression =
      "(http.request.uri.path contains \"/api/\")"

    ratelimit {
      characteristics =
        [
          "cf.colo.id",
          "ip.src"
        ]

      period =
        60

      requests_per_period =
        240

      mitigation_timeout =
        600

      requests_to_origin =
        true
    }
  }
}

resource "cloudflare_ruleset" "bot_management" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "autocto-bot-governance"

  description =
    "Governance-safe runtime bot mitigation"

  kind =
    "zone"

  phase =
    "http_request_firewall_managed"

  rules {
    enabled =
      true

    action =
      "managed_challenge"

    expression =
      "cf.bot_management.score lt 25"
  }
}

resource "cloudflare_page_rule" "api_cache_bypass" {
  zone_id =
    data.cloudflare_zone.primary.id

  target =
    "api.${var.cloudflare_zone}/*"

  priority =
    1

  actions {
    cache_level =
      "bypass"

    security_level =
      "high"

    disable_apps =
      false
  }
}

resource "cloudflare_page_rule" "websocket_runtime" {
  zone_id =
    data.cloudflare_zone.primary.id

  target =
    "ws.${var.cloudflare_zone}/*"

  priority =
    2

  actions {
    cache_level =
      "bypass"

    disable_performance =
      false

    security_level =
      "essentially_off"
  }
}

resource "cloudflare_list" "trusted_runtime_ips" {
  account_id =
    var.cloudflare_account_id

  name =
    "autocto-trusted-runtime-ips"

  description =
    "Trusted orchestration runtime infrastructure"

  kind =
    "ip"
}

resource "cloudflare_ruleset" "trusted_runtime_access" {
  zone_id =
    data.cloudflare_zone.primary.id

  name =
    "autocto-trusted-runtime-access"

  description =
    "Governance-safe trusted runtime access controls"

  kind =
    "zone"

  phase =
    "http_request_firewall_custom"

  rules {
    enabled =
      true

    action =
      "skip"

    expression =
      "ip.src in $${cloudflare_list.trusted_runtime_ips.name}"

    action_parameters {
      ruleset =
        "current"
    }
  }
}

output "cloudflare_zone_id" {
  description =
    "Primary Cloudflare zone identifier"

  value =
    data.cloudflare_zone.primary.id
}

output "cloudflare_zone_name" {
  description =
    "Primary Cloudflare zone name"

  value =
    data.cloudflare_zone.primary.name
}

output "cloudflare_nameservers" {
  description =
    "Cloudflare authoritative nameservers"

  value =
    data.cloudflare_zone.primary.name_servers
}

output "cloudflare_security_status" {
  description =
    "Enterprise-safe security governance status"

  value =
    "active"
}