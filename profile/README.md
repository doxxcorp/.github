<p align="center">
  <img src="https://raw.githubusercontent.com/doxx/doxx.net-style/main/logo-png/imagotype-white/imagotype-white-512.png" alt="doxx.net" width="300">
</p>

<h3 align="center">doxx.net corp: Internal Infrastructure</h3>

---

## Repositories

### Backend Services

| Repo | Description |
|------|-------------|
| [dn-auth](https://github.com/doxxcorp/dn-auth) | Authentication and configuration server (user configs, DNS configs, firewall rules, proxy settings) |
| [dn-config](https://github.com/doxxcorp/dn-config) | Config API: accounts, tunnels, domains, DNS records, firewall, proxy, Apple subscriptions, DOXX POW |
| [dn-dns](https://github.com/doxxcorp/dn-dns) | DNS resolver with per-tunnel blocking, authoritative DNS, DoH/DoT, DNSSEC, amplification defense |
| [dn-proxy](https://github.com/doxxcorp/dn-proxy) | Transparent proxy for geo-spoofing (location, timezone, language, browser fingerprint) |
| [dn-stats](https://github.com/doxxcorp/dn-stats) | Real-time monitoring: bandwidth, security events, DNS blocks via WebSocket |
| [dn-conntrack](https://github.com/doxxcorp/dn-conntrack) | Distributed connection tracking across backbone servers |
| [dn-onion](https://github.com/doxxcorp/dn-onion) | Onion routing daemon |
| [dn-ai](https://github.com/doxxcorp/dn-ai) | AI API gateway with WebSocket streaming |

### Client Applications

| Repo | Description |
|------|-------------|
| [clients](https://github.com/doxxcorp/clients) | iOS, macOS, and Android client applications |
| [a0x13](https://github.com/doxxcorp/a0x13) | Web portal and operations dashboard |

### Server Components

| Repo | Description |
|------|-------------|
| [ws-pro](https://github.com/doxxcorp/ws-pro) | Production WireSlammer multi-transport server (WSS, HTTPS, QUIC, SIP, ICMP) |

### Shared Libraries

| Repo | Description |
|------|-------------|
| [happyeyes](https://github.com/doxxcorp/happyeyes) | Happy Eyeballs resilient parallel connection library for Go |
| [shared](https://github.com/doxxcorp/shared) | Shared Go packages (firewall, monitors) |

---

## Moved to [github.com/doxx](https://github.com/doxx)

These repos have been migrated to Barrett Lyon's personal account for open source distribution:

| Old Location | New Location |
|-------------|--------------|
| doxxcorp/wireslammer | [doxx/wireslammer](https://github.com/doxx/wireslammer) |
| doxxcorp/DevSocket | [doxx/DevSocket](https://github.com/doxx/DevSocket) |
| doxxcorp/api-docs | [doxx/doxx.net-api-docs](https://github.com/doxx/doxx.net-api-docs) |
| doxxcorp/style | [doxx/doxx.net-style](https://github.com/doxx/doxx.net-style) |

---

## Service Communication

```
iOS/macOS App ──► dn-config (HTTPS :443)     Account, tunnel, DNS, firewall, proxy management
                      │
                      │ UDP notifications on config changes
                      ▼
              ┌───────────────────────────────────────────────┐
              │                                               │
         wg-server ◄── ws-pro          dn-dns          dn-proxy
          (:51820)    (:443/4443/      (:53/:853/:443)  (:8080)
              │        5060/ICMP)           │
              │                             │
              └──────── dn-auth ◄───────────┘
                       (:443, UDP :7076)
              │
              ▼
           dn-stats (UDP :6969) ──► WebSocket to clients
```

### UDP Notification Ports

| Port | Service | Source |
|------|---------|--------|
| 7070 | wg-server | dn-config |
| 7071 | dn-proxy | dn-config |
| 7072 | dn-dns | dn-config, wg-server |
| 7076 | dn-auth | dn-config |
| 6969 | dn-stats | wg-server, dn-dns |

---

## Public Resources

| Resource | URL |
|----------|-----|
| Product | [doxx.net](https://doxx.net) |
| Portal | [a0x13.doxx.net](https://a0x13.doxx.net) |
| API Docs | [github.com/doxx/doxx.net-api-docs](https://github.com/doxx/doxx.net-api-docs) |
| Style Guide | [github.com/doxx/doxx.net-style](https://github.com/doxx/doxx.net-style) |
| Open Source | [github.com/doxx](https://github.com/doxx) |
| Discord | [discord.gg/Gr9rByrEzZ](https://discord.gg/Gr9rByrEzZ) |

---

<p align="center">
  <sub>&copy; 2024-2026 doxx.net corp. All rights reserved.</sub>
</p>
