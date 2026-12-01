variable "image" {
  description = "The public container image for Westeros Travel Guide, pinned to its full Git commit SHA."
  type        = string
  default     = "ghcr.io/itsuserisblessofgod/westeros-travel-guide:cc40111266a7f78330e47841cad428748d9fbf62"
}

variable "internal_port" {
  description = "The port my service listens on inside the container - the contract's PORT"
  type        = number
  default     = 8080
}

variable "host_port" {
  description = "The port on my laptop: http://localhost:<host_port>/healthz"
  type        = number
  default     = 8080
}

variable "restart_policy" {
  description = "What Docker does when my service exits: no, on-failure, always or unless-stopped"
  type        = string
  default     = "no"
}
