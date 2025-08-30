# Configuration Reference

Config file path: `~/.config/gpa/config.toml`

```toml
[policy]
prefer_stable = true          # Prefer stable keywords
max_changes = 10              # Upper bound on total edited lines
allow_unmask = false          # Do not unmask hard-masked packages by default
allow_toolchain = false       # Avoid toolchain changes unless enabled

[llm]
provider = "none"            # none|ollama|cloud
send_context = false          # Redact host details unless enabled
model = "llama3:instruct"
endpoint = "http://localhost:11434"

[tui]
enabled = true

[paths]
etc_portage = "/etc/portage" # Real Portage config root
repo_dir = "/etc/portage"      # Git repo to track configs
```
