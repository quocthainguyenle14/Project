terraform {
  required_providers {
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 2.47.0"
    }
  }
}

provider "azuread" {
  # The provider will use Azure CLI authentication if az login has been run
}

data "azuread_client_config" "current" {}

resource "azuread_application" "oauth2_proxy" {
  display_name = "OAuth2-Proxy-CTO-Hub"
  owners       = [data.azuread_client_config.current.object_id]

  web {
    redirect_uris = ["https://localhost/oauth2/callback"]
    implicit_grant {
      access_token_issuance_enabled = false
      id_token_issuance_enabled     = true
    }
  }
}

resource "azuread_application_password" "oauth2_proxy" {
  application_object_id = azuread_application.oauth2_proxy.object_id
  display_name          = "oauth2-proxy-secret"
}

output "client_id" {
  value = azuread_application.oauth2_proxy.client_id
}

output "client_secret" {
  value     = azuread_application_password.oauth2_proxy.value
  sensitive = true
}

output "tenant_id" {
  value = data.azuread_client_config.current.tenant_id
}
