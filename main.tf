terraform {
  required_providers {
    kubernetes = {
      source = "hashicorp/kubernetes"
      version = "~> 2.36"
    }
  }
}
variable "image" {
  type = string
  validation {
    condition = can(regex("@sha256:[0-9a-f]{64}$", var.image))
    error_message = "Supply an immutable image digest."
  }
}
variable "namespace" {
  type = string
}
provider "kubernetes" {
  config_path = pathexpand("~/.kube/config")
}
resource "kubernetes_cron_job_v1" "verify" {
  metadata {
    name = "shadow-check"
    namespace = var.namespace
  }
  spec {
    schedule = "0 6 * * 1"
    concurrency_policy = "Forbid"
    job_template {
      metadata {}
      spec {
        backoff_limit = 1
        template {
          metadata {}
          spec {
            automount_service_account_token = false
            restart_policy = "Never"
            container {
              name = "check"
              image = var.image
              security_context {
                run_as_non_root = true
                run_as_user = 10001
                allow_privilege_escalation = false
              }
            }
          }
        }
      }
    }
  }
}
