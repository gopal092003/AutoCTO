=====================================================
# AUTOCTO SANDBOX FIREWALL RULES
=====================================================

version: 1

generated_by: autocto

generated_at_utc: "2026-05-25T00:00:00Z"

=====================================================
# GLOBAL FIREWALL DEFAULTS
=====================================================

defaults:
  input_policy: "DROP"

  output_policy: "DROP"

  forward_policy: "DROP"

  stateful_inspection_enabled: true

  connection_tracking_enabled: true

  nftables_enabled: true

  ipv6_enabled: false

=====================================================
# LOOPBACK RULES
=====================================================

loopback:
  enabled: true

  rules:
    - action: "ACCEPT"

      interface: "lo"

      protocol: "all"

      description: >
        Allow loopback traffic for
        isolated runtime operations.

=====================================================
# ESTABLISHED CONNECTIONS
=====================================================

established_connections:
  enabled: true

  rules:
    - action: "ACCEPT"

      connection_states:
        - "ESTABLISHED"

        - "RELATED"

      description: >
        Allow established and related
        connection traffic.

=====================================================
# INTERNAL SERVICE RULES
=====================================================

internal_services:

  memory_service:
    action: "ACCEPT"

    protocol: "tcp"

    destination_host: "memory-service"

    destination_port: 8091

    direction: "egress"

    description: >
      Allow communication with
      AutoCTO memory service.

  repo_service:
    action: "ACCEPT"

    protocol: "tcp"

    destination_host: "repo-service"

    destination_port: 8092

    direction: "egress"

    description: >
      Allow communication with
      AutoCTO repository service.

  realtime_server:
    action: "ACCEPT"

    protocol: "tcp"

    destination_host: "realtime-server"

    destination_port: 8093

    direction: "egress"

    description: >
      Allow realtime event streaming
      and websocket coordination.

  security_service:
    action: "ACCEPT"

    protocol: "tcp"

    destination_host: "security-service"

    destination_port: 8094

    direction: "egress"

    description: >
      Allow policy validation and
      security scanning requests.

=====================================================
# DNS RULES
=====================================================

dns:
  enabled: true

  nameservers:
    - "1.1.1.1"

    - "8.8.8.8"

  rules:
    - action: "ACCEPT"

      protocol: "udp"

      destination_port: 53

      direction: "egress"

      description: >
        Allow outbound DNS resolution.

=====================================================
# HTTPS EGRESS RULES
=====================================================

https_egress:
  enabled: true

  allowed_domains:
    - "github.com"

    - "api.github.com"

    - "raw.githubusercontent.com"

    - "pypi.org"

    - "files.pythonhosted.org"

    - "registry.npmjs.org"

  rules:
    - action: "ACCEPT"

      protocol: "tcp"

      destination_port: 443

      direction: "egress"

      description: >
        Allow outbound HTTPS traffic
        to approved destinations.

=====================================================
# BLOCKED DESTINATIONS
=====================================================

blocked_destinations:

  metadata_services:
    action: "DROP"

    destinations:
      - "169.254.169.254"

      - "metadata.google.internal"

      - "169.254.170.2"

    description: >
      Block cloud metadata endpoints
      to prevent credential access.

  localhost_protection:
    action: "DROP"

    destinations:
      - "127.0.0.1"

      - "::1"

      - "localhost"

    description: >
      Prevent localhost access to
      host-level services.

  container_runtime_sockets:
    action: "DROP"

    destinations:
      - "/var/run/docker.sock"

      - "/run/containerd/containerd.sock"

    description: >
      Prevent access to container
      runtime management sockets.

=====================================================
# PORT RESTRICTIONS
=====================================================

blocked_ports:
  inbound:
    - 22

    - 2375

    - 2376

    - 6443

  outbound:
    - 21

    - 23

    - 25

    - 161

    - 445

=====================================================
# EXECUTION CLASS NETWORK POLICIES
=====================================================

profiles:

  minimal:
    description: >
      Minimal isolated execution profile
      with restricted connectivity.

    allow_external_networking: false

    allow_internal_services: false

    max_connections: 4

    bandwidth_limit_mbps: 1

  standard:
    description: >
      Standard sandbox execution
      profile for engineering workflows.

    allow_external_networking: true

    allow_internal_services: true

    max_connections: 32

    bandwidth_limit_mbps: 25

  high_performance:
    description: >
      High throughput networking profile
      for builds and dependency retrieval.

    allow_external_networking: true

    allow_internal_services: true

    max_connections: 128

    bandwidth_limit_mbps: 100

  isolated_build:
    description: >
      Dedicated build runtime profile
      for CI/CD execution isolation.

    allow_external_networking: true

    allow_internal_services: true

    max_connections: 256

    bandwidth_limit_mbps: 250

=====================================================
# RATE LIMITING
=====================================================

rate_limiting:
  enabled: true

  max_packets_per_second: 5000

  max_new_connections_per_second: 50

  max_dns_queries_per_minute: 120

  burst_limit_packets: 10000

=====================================================
# NETWORK SECURITY CONTROLS
=====================================================

security:
  tcp_syn_flood_protection: true

  invalid_packet_drop_enabled: true

  ip_spoofing_protection: true

  icmp_rate_limiting_enabled: true

  arp_spoofing_detection_enabled: true

  network_namespace_enforcement: true

  packet_fragmentation_protection: true

=====================================================
# AUDIT LOGGING
=====================================================

audit_logging:
  enabled: true

  log_accepted_connections: true

  log_blocked_connections: true

  log_dns_queries: true

  log_rate_limit_violations: true

  log_suspicious_traffic_patterns: true

=====================================================
# MONITORING
=====================================================

monitoring:
  metrics_enabled: true

  export_connection_metrics: true

  export_bandwidth_metrics: true

  export_packet_drop_metrics: true

  export_firewall_violation_metrics: true

  metrics_interval_seconds: 5

=====================================================
# ALERTING
=====================================================

alerts:
  blocked_connection_threshold: 20

  suspicious_traffic_threshold: 10

  excessive_bandwidth_threshold_mbps: 200

  excessive_dns_query_threshold: 50

=====================================================
# DIAGNOSTICS
=====================================================

diagnostics:
  snapshot_enabled: true

  firewall_trace_enabled: true

  connection_tracking_snapshot_enabled: true

  packet_audit_logging_enabled: true

  nftables_export_enabled: true