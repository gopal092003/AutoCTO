terraform {
  required_providers {
    vercel = {
      source  = "vercel/vercel"
      version = "~> 1.10"
    }
  }
}

provider "vercel" {
  api_token =
    var.vercel_api_token

  team =
    var.vercel_team_id
}

data "vercel_project_directory" "web" {
  path =
    "${path.root}/../../apps/web"
}

resource "vercel_project" "autocto_web" {
  name =
    "autocto-web"

  framework =
    "nextjs"

  root_directory =
    data.vercel_project_directory.web.path

  git_repository = {
    type =
      "github"

    repo =
      var.github_repository
  }

  build_command =
    "pnpm build"

  install_command =
    "pnpm install --frozen-lockfile"

  output_directory =
    ".next"

  development_command =
    "pnpm dev"

  node_version =
    "20.x"

  serverless_function_region =
    "iad1"

  environment = [
    {
      key =
        "NEXT_PUBLIC_APP_ENV"

      value =
        var.environment

      target =
        [
          "production",
          "preview",
          "development"
        ]
    },

    {
      key =
        "NEXTAUTH_URL"

      value =
        var.nextauth_url

      target =
        [
          "production",
          "preview"
        ]
    },

    {
      key =
        "NEXTAUTH_SECRET"

      value =
        var.nextauth_secret

      target =
        [
          "production",
          "preview"
        ]

      sensitive =
        true
    },

    {
      key =
        "AUTOCTO_API_URL"

      value =
        var.autocto_api_url

      target =
        [
          "production",
          "preview",
          "development"
        ]
    },

    {
      key =
        "AUTOCTO_WS_URL"

      value =
        var.autocto_ws_url

      target =
        [
          "production",
          "preview",
          "development"
        ]
    },

    {
      key =
        "AUTOCTO_WEBHOOK_SECRET"

      value =
        var.autocto_webhook_secret

      target =
        [
          "production",
          "preview"
        ]

      sensitive =
        true
    },

    {
      key =
        "GITHUB_CLIENT_ID"

      value =
        var.github_client_id

      target =
        [
          "production",
          "preview"
        ]
    },

    {
      key =
        "GITHUB_CLIENT_SECRET"

      value =
        var.github_client_secret

      target =
        [
          "production",
          "preview"
        ]

      sensitive =
        true
    }
  ]
}

resource "vercel_deployment" "autocto_web_production" {
  project_id =
    vercel_project.autocto_web.id

  production =
    true

  files = data.vercel_project_directory.web.files

  path_prefix =
    data.vercel_project_directory.web.path

  team =
    var.vercel_team_id
}

resource "vercel_project_domain" "primary_domain" {
  project_id =
    vercel_project.autocto_web.id

  domain =
    var.vercel_domain
}

resource "vercel_project_domain" "preview_domain" {
  project_id =
    vercel_project.autocto_web.id

  domain =
    "preview.${var.vercel_domain}"
}

resource "vercel_project_environment_variable" "runtime_environment" {
  project_id =
    vercel_project.autocto_web.id

  key =
    "AUTOCTO_RUNTIME_MODE"

  value =
    "deterministic-governance"

  target =
    [
      "production",
      "preview",
      "development"
    ]
}

resource "vercel_project_environment_variable" "audit_mode" {
  project_id =
    vercel_project.autocto_web.id

  key =
    "AUTOCTO_AUDIT_RETENTION"

  value =
    "immutable"

  target =
    [
      "production",
      "preview"
    ]
}

resource "vercel_project_environment_variable" "deployment_guardrails" {
  project_id =
    vercel_project.autocto_web.id

  key =
    "AUTOCTO_DEPLOYMENT_GUARDRAILS"

  value =
    "enabled"

  target =
    [
      "production",
      "preview"
    ]
}

output "vercel_project_id" {
  description =
    "AutoCTO Vercel project identifier"

  value =
    vercel_project.autocto_web.id
}

output "vercel_project_name" {
  description =
    "AutoCTO Vercel project name"

  value =
    vercel_project.autocto_web.name
}

output "vercel_production_url" {
  description =
    "Production deployment URL"

  value =
    vercel_deployment.autocto_web_production.url
}

output "vercel_primary_domain" {
  description =
    "Primary custom domain"

  value =
    vercel_project_domain.primary_domain.domain
}