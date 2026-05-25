variable "project_name" {
  description =
    "Deterministic orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for governance-safe CDN runtime"

  type =
    string

  validation {
    condition =
      contains(
        [
          "development",
          "staging",
          "production"
        ],
        var.environment
      )

    error_message =
      "Environment must be development, staging, or production."
  }
}

variable "aws_region" {
  description =
    "AWS region for orchestration edge infrastructure"

  type =
    string

  default =
    "us-east-1"
}

variable "domain_name" {
  description =
    "Primary governance-safe orchestration platform domain"

  type =
    string
}

variable "aliases" {
  description =
    "Additional CDN aliases for orchestration ingress routing"

  type =
    list(string)

  default =
    []
}

variable "origin_domain_name" {
  description =
    "Primary origin domain for deterministic orchestration runtime"

  type =
    string
}

variable "origin_id" {
  description =
    "CloudFront origin identifier"

  type =
    string

  default =
    "autocto-origin"
}

variable "origin_path" {
  description =
    "Optional orchestration runtime origin path"

  type =
    string

  default =
    ""
}

variable "enable_origin_shield" {
  description =
    "Enable CloudFront Origin Shield for governance-safe edge caching"

  type =
    bool

  default =
    true
}

variable "origin_shield_region" {
  description =
    "AWS region for CloudFront Origin Shield"

  type =
    string

  default =
    "ap-south-1"
}

variable "enable_waf" {
  description =
    "Enable AWS WAF protection for orchestration ingress runtime"

  type =
    bool

  default =
    true
}

variable "waf_rate_limit" {
  description =
    "Request threshold for governance-safe WAF rate limiting"

  type =
    number

  default =
    2000
}

variable "enable_geo_restriction" {
  description =
    "Enable geographic access governance for orchestration runtime"

  type =
    bool

  default =
    false
}

variable "geo_restriction_type" {
  description =
    "Geo restriction enforcement mode"

  type =
    string

  default =
    "whitelist"

  validation {
    condition =
      contains(
        [
          "whitelist",
          "blacklist"
        ],
        var.geo_restriction_type
      )

    error_message =
      "Geo restriction type must be whitelist or blacklist."
  }
}

variable "geo_restriction_locations" {
  description =
    "Country codes for governance-safe orchestration access restrictions"

  type =
    list(string)

  default =
    []
}

variable "price_class" {
  description =
    "CloudFront edge price class for deterministic orchestration delivery"

  type =
    string

  default =
    "PriceClass_200"

  validation {
    condition =
      contains(
        [
          "PriceClass_All",
          "PriceClass_200",
          "PriceClass_100"
        ],
        var.price_class
      )

    error_message =
      "Price class must be PriceClass_All, PriceClass_200, or PriceClass_100."
  }
}

variable "minimum_protocol_version" {
  description =
    "Minimum TLS protocol version for governance-safe ingress security"

  type =
    string

  default =
    "TLSv1.2_2021"
}

variable "ssl_support_method" {
  description =
    "SSL support method for orchestration edge delivery"

  type =
    string

  default =
    "sni-only"
}

variable "acm_certificate_arn" {
  description =
    "ACM certificate ARN for governance-safe TLS termination"

  type =
    string
}

variable "default_root_object" {
  description =
    "Default object served by orchestration CDN runtime"

  type =
    string

  default =
    "index.html"
}

variable "enable_ipv6" {
  description =
    "Enable IPv6 delivery for deterministic orchestration runtime"

  type =
    bool

  default =
    true
}

variable "enable_compression" {
  description =
    "Enable automatic compression for orchestration edge responses"

  type =
    bool

  default =
    true
}

variable "default_cache_ttl" {
  description =
    "Default CDN cache retention duration in seconds"

  type =
    number

  default =
    3600
}

variable "max_cache_ttl" {
  description =
    "Maximum CDN cache retention duration in seconds"

  type =
    number

  default =
    86400
}

variable "min_cache_ttl" {
  description =
    "Minimum CDN cache retention duration in seconds"

  type =
    number

  default =
    0
}

variable "enable_access_logging" {
  description =
    "Enable governance-safe CDN access logging"

  type =
    bool

  default =
    true
}

variable "logging_bucket_domain_name" {
  description =
    "S3 bucket domain name for immutable CDN access logging"

  type =
    string

  default =
    null
}

variable "logging_include_cookies" {
  description =
    "Include cookies in governance-safe CDN access logs"

  type =
    bool

  default =
    false
}

variable "enable_real_time_metrics" {
  description =
    "Enable real-time observability for orchestration edge runtime"

  type =
    bool

  default =
    true
}

variable "custom_error_responses" {
  description =
    "Custom error response configuration for orchestration edge delivery"

  type = list(object({
    error_code            = number
    response_code         = number
    response_page_path    = string
    error_caching_min_ttl = number
  }))

  default =
    [
      {
        error_code =
          403

        response_code =
          200

        response_page_path =
          "/index.html"

        error_caching_min_ttl =
          60
      },

      {
        error_code =
          404

        response_code =
          200

        response_page_path =
          "/index.html"

        error_caching_min_ttl =
          60
      }
    ]
}

variable "response_headers_policy_id" {
  description =
    "CloudFront response headers policy identifier"

  type =
    string

  default =
    null
}

variable "cache_policy_id" {
  description =
    "CloudFront cache policy identifier"

  type =
    string

  default =
    null
}

variable "origin_request_policy_id" {
  description =
    "CloudFront origin request policy identifier"

  type =
    string

  default =
    null
}

variable "enable_origin_access_control" {
  description =
    "Enable Origin Access Control for governance-safe origin protection"

  type =
    bool

  default =
    true
}

variable "web_acl_scope" {
  description =
    "AWS WAF scope for orchestration edge governance"

  type =
    string

  default =
    "CLOUDFRONT"
}

variable "tags" {
  description =
    "Additional governance-aware orchestration CDN infrastructure tags"

  type =
    map(string)

  default =
    {}
}