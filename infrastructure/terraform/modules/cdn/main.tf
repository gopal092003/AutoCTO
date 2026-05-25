locals {
  common_tags = merge(
    {
      Project =
        var.project_name

      Environment =
        var.environment

      ManagedBy =
        "Terraform"

      Platform =
        "AutoCTO"

      Runtime =
        "Deterministic-Orchestration"

      Governance =
        "Audit-Safe"
    },
    var.tags
  );

  distribution_comment =
    "${var.project_name}-${var.environment}-cdn";
}

resource "aws_cloudfront_origin_access_control" "main" {
  count =
    var.enable_origin_access_control
    ? 1
    : 0;

  name =
    "${local.distribution_comment}-oac"

  description =
    "Governance-safe orchestration origin access control"

  origin_access_control_origin_type =
    "s3"

  signing_behavior =
    "always"

  signing_protocol =
    "sigv4"
}

resource "aws_wafv2_web_acl" "main" {
  count =
    var.enable_waf
    ? 1
    : 0;

  provider =
    aws.us_east_1

  name =
    "${local.distribution_comment}-waf"

  description =
    "Governance-safe orchestration edge firewall"

  scope =
    var.web_acl_scope

  default_action {
    allow {}
  }

  visibility_config {
    cloudwatch_metrics_enabled =
      true

    metric_name =
      "${local.distribution_comment}-waf"

    sampled_requests_enabled =
      true
  }

  rule {
    name =
      "AWSManagedRulesCommonRuleSet"

    priority =
      1

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        vendor_name =
          "AWS"

        name =
          "AWSManagedRulesCommonRuleSet"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled =
        true

      metric_name =
        "aws-common-rule-set"

      sampled_requests_enabled =
        true
    }
  }

  rule {
    name =
      "AWSManagedRulesKnownBadInputsRuleSet"

    priority =
      2

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        vendor_name =
          "AWS"

        name =
          "AWSManagedRulesKnownBadInputsRuleSet"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled =
        true

      metric_name =
        "aws-known-bad-inputs"

      sampled_requests_enabled =
        true
    }
  }

  rule {
    name =
      "GovernanceSafeRateLimit"

    priority =
      3

    action {
      block {}
    }

    statement {
      rate_based_statement {
        limit =
          var.waf_rate_limit

        aggregate_key_type =
          "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled =
        true

      metric_name =
        "governance-safe-rate-limit"

      sampled_requests_enabled =
        true
    }
  }

  tags =
    local.common_tags
}

resource "aws_cloudfront_response_headers_policy" "security" {
  count =
    var.response_headers_policy_id == null
    ? 1
    : 0;

  name =
    "${local.distribution_comment}-security-headers"

  security_headers_config {
    content_security_policy {
      content_security_policy =
        "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; connect-src 'self' https: wss:;"

      override =
        true
    }

    content_type_options {
      override =
        true
    }

    frame_options {
      frame_option =
        "DENY"

      override =
        true
    }

    referrer_policy {
      referrer_policy =
        "strict-origin-when-cross-origin"

      override =
        true
    }

    strict_transport_security {
      access_control_max_age_sec =
        31536000

      include_subdomains =
        true

      preload =
        true

      override =
        true
    }

    xss_protection {
      protection =
        true

      mode_block =
        true

      override =
        true
    }
  }

  custom_headers_config {
    items {
      header =
        "X-Orchestration-Runtime"

      value =
        "deterministic-governance"

      override =
        true
    }

    items {
      header =
        "X-Governance-State"

      value =
        "audit-safe"

      override =
        true
    }
  }
}

resource "aws_cloudfront_cache_policy" "main" {
  count =
    var.cache_policy_id == null
    ? 1
    : 0;

  name =
    "${local.distribution_comment}-cache-policy"

  default_ttl =
    var.default_cache_ttl

  max_ttl =
    var.max_cache_ttl

  min_ttl =
    var.min_cache_ttl

  parameters_in_cache_key_and_forwarded_to_origin {
    cookies_config {
      cookie_behavior =
        "none"
    }

    headers_config {
      header_behavior =
        "none"
    }

    query_strings_config {
      query_string_behavior =
        "all"
    }

    enable_accept_encoding_brotli =
      true

    enable_accept_encoding_gzip =
      true
  }
}

resource "aws_cloudfront_origin_request_policy" "main" {
  count =
    var.origin_request_policy_id == null
    ? 1
    : 0;

  name =
    "${local.distribution_comment}-origin-policy"

  cookies_config {
    cookie_behavior =
      "all"
  }

  headers_config {
    header_behavior =
      "whitelist"

    headers {
      items =
        [
          "Authorization",
          "CloudFront-Forwarded-Proto",
          "Host",
          "Origin"
        ]
    }
  }

  query_strings_config {
    query_string_behavior =
      "all"
  }
}

resource "aws_cloudfront_distribution" "main" {
  enabled =
    true

  is_ipv6_enabled =
    var.enable_ipv6

  comment =
    local.distribution_comment

  default_root_object =
    var.default_root_object

  aliases =
    concat(
      [
        var.domain_name
      ],
      var.aliases
    )

  web_acl_id =
    var.enable_waf
    ? aws_wafv2_web_acl.main[0].arn
    : null

  origin {
    domain_name =
      var.origin_domain_name

    origin_id =
      var.origin_id

    origin_path =
      var.origin_path

    dynamic "origin_shield" {
      for_each =
        var.enable_origin_shield
        ? [1]
        : [];

      content {
        enabled =
          true

        origin_shield_region =
          var.origin_shield_region
      }
    }

    dynamic "origin_access_control_id" {
      for_each =
        var.enable_origin_access_control
        ? [aws_cloudfront_origin_access_control.main[0].id]
        : [];

      content =
        origin_access_control_id.value
    }

    custom_origin_config {
      http_port =
        80

      https_port =
        443

      origin_protocol_policy =
        "https-only"

      origin_ssl_protocols =
        [
          "TLSv1.2"
        ]
    }
  }

  default_cache_behavior {
    allowed_methods =
      [
        "GET",
        "HEAD",
        "OPTIONS",
        "PUT",
        "PATCH",
        "POST",
        "DELETE"
      ]

    cached_methods =
      [
        "GET",
        "HEAD"
      ]

    target_origin_id =
      var.origin_id

    viewer_protocol_policy =
      "redirect-to-https"

    compress =
      var.enable_compression

    cache_policy_id =
      var.cache_policy_id != null
      ? var.cache_policy_id
      : aws_cloudfront_cache_policy.main[0].id

    origin_request_policy_id =
      var.origin_request_policy_id != null
      ? var.origin_request_policy_id
      : aws_cloudfront_origin_request_policy.main[0].id

    response_headers_policy_id =
      var.response_headers_policy_id != null
      ? var.response_headers_policy_id
      : aws_cloudfront_response_headers_policy.security[0].id
  }

  dynamic "custom_error_response" {
    for_each =
      var.custom_error_responses;

    content {
      error_code =
        custom_error_response.value.error_code

      response_code =
        custom_error_response.value.response_code

      response_page_path =
        custom_error_response.value.response_page_path

      error_caching_min_ttl =
        custom_error_response.value.error_caching_min_ttl
    }
  }

  restrictions {
    geo_restriction {
      restriction_type =
        var.enable_geo_restriction
        ? var.geo_restriction_type
        : "none"

      locations =
        var.enable_geo_restriction
        ? var.geo_restriction_locations
        : []
    }
  }

  viewer_certificate {
    acm_certificate_arn =
      var.acm_certificate_arn

    ssl_support_method =
      var.ssl_support_method

    minimum_protocol_version =
      var.minimum_protocol_version
  }

  dynamic "logging_config" {
    for_each =
      var.enable_access_logging &&
      var.logging_bucket_domain_name != null
      ? [1]
      : [];

    content {
      bucket =
        var.logging_bucket_domain_name

      include_cookies =
        var.logging_include_cookies

      prefix =
        "${local.distribution_comment}/"
    }
  }

  price_class =
    var.price_class

  retain_on_delete =
    false

  wait_for_deployment =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        local.distribution_comment
    }
  );
}

resource "aws_cloudwatch_metric_alarm" "4xx_error_rate" {
  alarm_name =
    "${local.distribution_comment}-4xx-error-rate"

  alarm_description =
    "Governance-safe orchestration CDN client error monitoring"

  namespace =
    "AWS/CloudFront"

  metric_name =
    "4xxErrorRate"

  statistic =
    "Average"

  period =
    300

  evaluation_periods =
    2

  threshold =
    5

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    DistributionId =
      aws_cloudfront_distribution.main.id

    Region =
      "Global"
  }

  tags =
    local.common_tags
}

resource "aws_cloudwatch_metric_alarm" "5xx_error_rate" {
  alarm_name =
    "${local.distribution_comment}-5xx-error-rate"

  alarm_description =
    "Deterministic orchestration CDN origin error monitoring"

  namespace =
    "AWS/CloudFront"

  metric_name =
    "5xxErrorRate"

  statistic =
    "Average"

  period =
    300

  evaluation_periods =
    2

  threshold =
    2

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    DistributionId =
      aws_cloudfront_distribution.main.id

    Region =
      "Global"
  }

  tags =
    local.common_tags
}

resource "aws_cloudwatch_metric_alarm" "high_request_volume" {
  alarm_name =
    "${local.distribution_comment}-request-volume"

  alarm_description =
    "Governance-safe orchestration CDN request surge monitoring"

  namespace =
    "AWS/CloudFront"

  metric_name =
    "Requests"

  statistic =
    "Sum"

  period =
    300

  evaluation_periods =
    1

  threshold =
    100000

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    DistributionId =
      aws_cloudfront_distribution.main.id

    Region =
      "Global"
  }

  tags =
    local.common_tags
}