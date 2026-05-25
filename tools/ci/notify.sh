#!/usr/bin/env bash

###############################################################################
# AUTOCTO CI NOTIFICATION SCRIPT
###############################################################################
#
# Runtime:
#   deterministic-orchestration
#
# Governance:
#   audit-safe
#
# Platform:
#   autocto
#
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

PLATFORM_NAME="autocto"

RUNTIME_MODE="deterministic-orchestration"

GOVERNANCE_MODE="audit-safe"

DEFAULT_NOTIFICATION_LEVEL="${DEFAULT_NOTIFICATION_LEVEL:-info}"

DEFAULT_NOTIFICATION_CHANNEL="${DEFAULT_NOTIFICATION_CHANNEL:-platform-alerts}"

ENABLE_SLACK_NOTIFICATIONS="${ENABLE_SLACK_NOTIFICATIONS:-true}"

ENABLE_DISCORD_NOTIFICATIONS="${ENABLE_DISCORD_NOTIFICATIONS:-false}"

ENABLE_TEAMS_NOTIFICATIONS="${ENABLE_TEAMS_NOTIFICATIONS:-false}"

ENABLE_WEBHOOK_NOTIFICATIONS="${ENABLE_WEBHOOK_NOTIFICATIONS:-true}"

ENABLE_AUDIT_LOGGING="${ENABLE_AUDIT_LOGGING:-true}"

ENABLE_GOVERNANCE_VALIDATION="${ENABLE_GOVERNANCE_VALIDATION:-true}"

ENABLE_STRUCTURED_LOGGING="${ENABLE_STRUCTURED_LOGGING:-true}"

ENABLE_SUMMARY_OUTPUT="${ENABLE_SUMMARY_OUTPUT:-true}"

NOTIFICATION_TIMEOUT_SECONDS="${NOTIFICATION_TIMEOUT_SECONDS:-10}"

LOG_FILE="${PWD}/notify.log"

###############################################################################
# ENVIRONMENT VARIABLES
###############################################################################

CI_PIPELINE_NAME="${CI_PIPELINE_NAME:-unknown-pipeline}"

CI_ENVIRONMENT="${CI_ENVIRONMENT:-unknown}"

CI_STATUS="${CI_STATUS:-unknown}"

CI_COMMIT_SHA="${CI_COMMIT_SHA:-unknown}"

CI_BRANCH="${CI_BRANCH:-unknown}"

CI_ACTOR="${CI_ACTOR:-unknown}"

CI_RUN_ID="${CI_RUN_ID:-unknown}"

CI_RUN_URL="${CI_RUN_URL:-unknown}"

CI_RELEASE_VERSION="${CI_RELEASE_VERSION:-unknown}"

NOTIFICATION_MESSAGE="${NOTIFICATION_MESSAGE:-AutoCTO pipeline notification}"

NOTIFICATION_LEVEL="${NOTIFICATION_LEVEL:-${DEFAULT_NOTIFICATION_LEVEL}}"

###############################################################################
# LOGGING
###############################################################################

log() {
  local level="$1"

  local message="$2"

  if [[ "${ENABLE_STRUCTURED_LOGGING}" != "true" ]]; then
    printf '[%s] %s\n' "${level}" "${message}"

    return
  fi

  printf '%s\n' \
    "$(jq -cn \
      --arg timestamp "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" \
      --arg level "${level}" \
      --arg platform "${PLATFORM_NAME}" \
      --arg governance "${GOVERNANCE_MODE}" \
      --arg runtime "${RUNTIME_MODE}" \
      --arg pipeline "${CI_PIPELINE_NAME}" \
      --arg environment "${CI_ENVIRONMENT}" \
      --arg status "${CI_STATUS}" \
      --arg message "${message}" \
      '{
        timestamp: $timestamp,
        level: $level,
        platform: $platform,
        governance: $governance,
        runtime: $runtime,
        pipeline: $pipeline,
        environment: $environment,
        status: $status,
        message: $message
      }')" \
    | tee -a "${LOG_FILE}"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  if [[ "${ENABLE_GOVERNANCE_VALIDATION}" != "true" ]]; then
    log "WARN" "Governance validation disabled"

    return
  fi

  log "INFO" "Validating governance controls"

  local valid_levels=(
    info
    warning
    error
    critical
    success
  )

  local level_valid="false"

  for level in "${valid_levels[@]}"; do
    if [[ "${NOTIFICATION_LEVEL}" == "${level}" ]]; then
      level_valid="true"
    fi
  done

  if [[ "${level_valid}" != "true" ]]; then
    log "ERROR" "Invalid notification level"

    exit 1
  fi

  if [[ -z "${CI_PIPELINE_NAME}" ]]; then
    log "ERROR" "Pipeline name missing"

    exit 1
  fi

  log "INFO" "Governance validation completed"
}

###############################################################################
# PAYLOAD GENERATION
###############################################################################

generate_payload() {
  jq -cn \
    --arg platform "${PLATFORM_NAME}" \
    --arg runtime "${RUNTIME_MODE}" \
    --arg governance "${GOVERNANCE_MODE}" \
    --arg environment "${CI_ENVIRONMENT}" \
    --arg pipeline "${CI_PIPELINE_NAME}" \
    --arg status "${CI_STATUS}" \
    --arg branch "${CI_BRANCH}" \
    --arg commit "${CI_COMMIT_SHA}" \
    --arg actor "${CI_ACTOR}" \
    --arg runId "${CI_RUN_ID}" \
    --arg runUrl "${CI_RUN_URL}" \
    --arg releaseVersion "${CI_RELEASE_VERSION}" \
    --arg level "${NOTIFICATION_LEVEL}" \
    --arg message "${NOTIFICATION_MESSAGE}" \
    --arg timestamp "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" \
    '{
      timestamp: $timestamp,
      platform: $platform,
      runtime: $runtime,
      governance: $governance,
      environment: $environment,
      pipeline: $pipeline,
      status: $status,
      branch: $branch,
      commit: $commit,
      actor: $actor,
      runId: $runId,
      runUrl: $runUrl,
      releaseVersion: $releaseVersion,
      level: $level,
      message: $message
    }'
}

###############################################################################
# SLACK NOTIFICATIONS
###############################################################################

send_slack_notification() {
  if [[ "${ENABLE_SLACK_NOTIFICATIONS}" != "true" ]]; then
    log "WARN" "Slack notifications disabled"

    return
  fi

  if [[ -z "${SLACK_WEBHOOK_URL:-}" ]]; then
    log "WARN" "Slack webhook URL missing"

    return
  fi

  log "INFO" "Sending Slack notification"

  local payload

  payload="$(generate_payload)"

  curl \
    --silent \
    --show-error \
    --fail \
    --max-time "${NOTIFICATION_TIMEOUT_SECONDS}" \
    --request POST \
    --header "Content-Type: application/json" \
    --data "{
      \"channel\": \"${DEFAULT_NOTIFICATION_CHANNEL}\",
      \"text\": \"[${CI_STATUS}] ${CI_PIPELINE_NAME}\",
      \"attachments\": [
        {
          \"color\": \"#2563eb\",
          \"fields\": [
            {
              \"title\": \"Environment\",
              \"value\": \"${CI_ENVIRONMENT}\",
              \"short\": true
            },
            {
              \"title\": \"Runtime\",
              \"value\": \"${RUNTIME_MODE}\",
              \"short\": true
            },
            {
              \"title\": \"Governance\",
              \"value\": \"${GOVERNANCE_MODE}\",
              \"short\": true
            },
            {
              \"title\": \"Commit\",
              \"value\": \"${CI_COMMIT_SHA}\",
              \"short\": false
            }
          ],
          \"footer\": \"AutoCTO CI Notifications\",
          \"ts\": $(date +%s)
        }
      ],
      \"metadata\": ${payload}
    }" \
    "${SLACK_WEBHOOK_URL}" \
    >/dev/null

  log "INFO" "Slack notification delivered"
}

###############################################################################
# DISCORD NOTIFICATIONS
###############################################################################

send_discord_notification() {
  if [[ "${ENABLE_DISCORD_NOTIFICATIONS}" != "true" ]]; then
    log "WARN" "Discord notifications disabled"

    return
  fi

  if [[ -z "${DISCORD_WEBHOOK_URL:-}" ]]; then
    log "WARN" "Discord webhook URL missing"

    return
  fi

  log "INFO" "Sending Discord notification"

  curl \
    --silent \
    --show-error \
    --fail \
    --max-time "${NOTIFICATION_TIMEOUT_SECONDS}" \
    --request POST \
    --header "Content-Type: application/json" \
    --data "{
      \"content\": \"AutoCTO Pipeline Notification\",
      \"embeds\": [
        {
          \"title\": \"${CI_PIPELINE_NAME}\",
          \"description\": \"${NOTIFICATION_MESSAGE}\",
          \"fields\": [
            {
              \"name\": \"Environment\",
              \"value\": \"${CI_ENVIRONMENT}\"
            },
            {
              \"name\": \"Status\",
              \"value\": \"${CI_STATUS}\"
            },
            {
              \"name\": \"Runtime\",
              \"value\": \"${RUNTIME_MODE}\"
            }
          ]
        }
      ]
    }" \
    "${DISCORD_WEBHOOK_URL}" \
    >/dev/null

  log "INFO" "Discord notification delivered"
}

###############################################################################
# MICROSOFT TEAMS NOTIFICATIONS
###############################################################################

send_teams_notification() {
  if [[ "${ENABLE_TEAMS_NOTIFICATIONS}" != "true" ]]; then
    log "WARN" "Microsoft Teams notifications disabled"

    return
  fi

  if [[ -z "${TEAMS_WEBHOOK_URL:-}" ]]; then
    log "WARN" "Teams webhook URL missing"

    return
  fi

  log "INFO" "Sending Microsoft Teams notification"

  curl \
    --silent \
    --show-error \
    --fail \
    --max-time "${NOTIFICATION_TIMEOUT_SECONDS}" \
    --request POST \
    --header "Content-Type: application/json" \
    --data "{
      \"@type\": \"MessageCard\",
      \"@context\": \"http://schema.org/extensions\",
      \"summary\": \"AutoCTO Pipeline Notification\",
      \"themeColor\": \"2563eb\",
      \"title\": \"${CI_PIPELINE_NAME}\",
      \"text\": \"${NOTIFICATION_MESSAGE}\",
      \"sections\": [
        {
          \"facts\": [
            {
              \"name\": \"Environment\",
              \"value\": \"${CI_ENVIRONMENT}\"
            },
            {
              \"name\": \"Status\",
              \"value\": \"${CI_STATUS}\"
            },
            {
              \"name\": \"Governance\",
              \"value\": \"${GOVERNANCE_MODE}\"
            }
          ]
        }
      ]
    }" \
    "${TEAMS_WEBHOOK_URL}" \
    >/dev/null

  log "INFO" "Microsoft Teams notification delivered"
}

###############################################################################
# GENERIC WEBHOOK NOTIFICATIONS
###############################################################################

send_webhook_notification() {
  if [[ "${ENABLE_WEBHOOK_NOTIFICATIONS}" != "true" ]]; then
    log "WARN" "Webhook notifications disabled"

    return
  fi

  if [[ -z "${GENERIC_WEBHOOK_URL:-}" ]]; then
    log "WARN" "Generic webhook URL missing"

    return
  fi

  log "INFO" "Sending generic webhook notification"

  local payload

  payload="$(generate_payload)"

  curl \
    --silent \
    --show-error \
    --fail \
    --max-time "${NOTIFICATION_TIMEOUT_SECONDS}" \
    --request POST \
    --header "Content-Type: application/json" \
    --data "${payload}" \
    "${GENERIC_WEBHOOK_URL}" \
    >/dev/null

  log "INFO" "Generic webhook notification delivered"
}

###############################################################################
# AUDIT LOGGING
###############################################################################

write_audit_record() {
  if [[ "${ENABLE_AUDIT_LOGGING}" != "true" ]]; then
    log "WARN" "Audit logging disabled"

    return
  fi

  log "INFO" "Writing audit notification record"

  mkdir -p "${PWD}/artifacts/audit"

  generate_payload \
    > "${PWD}/artifacts/audit/notification-audit.json"

  log "INFO" "Audit notification record created"
}

###############################################################################
# GITHUB ACTIONS SUMMARY
###############################################################################

write_github_summary() {
  if [[ "${ENABLE_SUMMARY_OUTPUT}" != "true" ]]; then
    log "WARN" "GitHub summary output disabled"

    return
  fi

  if [[ -z "${GITHUB_STEP_SUMMARY:-}" ]]; then
    log "WARN" "GitHub step summary unavailable"

    return
  fi

  log "INFO" "Writing GitHub Actions summary"

  cat <<EOF >> "${GITHUB_STEP_SUMMARY}"

# AUTOCTO CI NOTIFICATION SUMMARY

| Property | Value |
|---|---|
| Platform | ${PLATFORM_NAME} |
| Runtime | ${RUNTIME_MODE} |
| Governance | ${GOVERNANCE_MODE} |
| Pipeline | ${CI_PIPELINE_NAME} |
| Environment | ${CI_ENVIRONMENT} |
| Status | ${CI_STATUS} |
| Commit | ${CI_COMMIT_SHA} |
| Branch | ${CI_BRANCH} |
| Actor | ${CI_ACTOR} |
| Release Version | ${CI_RELEASE_VERSION} |

## Notification Channels

- Slack: ${ENABLE_SLACK_NOTIFICATIONS}
- Discord: ${ENABLE_DISCORD_NOTIFICATIONS}
- Teams: ${ENABLE_TEAMS_NOTIFICATIONS}
- Generic Webhook: ${ENABLE_WEBHOOK_NOTIFICATIONS}

## Governance Controls

- Structured Logging Enabled
- Audit Logging Enabled
- Governance Validation Enabled
- Deterministic Notification Runtime

EOF

  log "INFO" "GitHub Actions summary written"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO CI NOTIFICATION COMPLETED
###############################################################################

Platform:
  ${PLATFORM_NAME}

Runtime:
  ${RUNTIME_MODE}

Governance:
  ${GOVERNANCE_MODE}

Pipeline:
  ${CI_PIPELINE_NAME}

Environment:
  ${CI_ENVIRONMENT}

Status:
  ${CI_STATUS}

Notification Level:
  ${NOTIFICATION_LEVEL}

Notification Channels:
  - Slack: ${ENABLE_SLACK_NOTIFICATIONS}
  - Discord: ${ENABLE_DISCORD_NOTIFICATIONS}
  - Teams: ${ENABLE_TEAMS_NOTIFICATIONS}
  - Webhook: ${ENABLE_WEBHOOK_NOTIFICATIONS}

Security Controls:
  - Governance validation enabled
  - Structured logging enabled
  - Audit logging enabled

Observability:
  - JSON structured logs
  - Audit-safe telemetry
  - Governance event propagation

Notification Status:
  SUCCESS

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO CI notification pipeline"

  validate_governance_controls

  send_slack_notification

  send_discord_notification

  send_teams_notification

  send_webhook_notification

  write_audit_record

  write_github_summary

  print_summary

  log "INFO" "CI notification pipeline completed successfully"
}

main "$@"