# API Registry

Track and call all your APIs from one config file. No more scattered .env files and forgotten credentials.

[Read the full story →](https://dev.to/0012303/i-track-every-api-i-use-in-a-single-json-file-heres-my-system-46c5)

## Quick Start

```bash
# List registered APIs
python registry.py list

# Add an API
python registry.py add stripe https://api.stripe.com --auth-type bearer --auth-env STRIPE_KEY

# Call an API
python registry.py call github /user/repos
```

## Config Format (`~/.api-registry.json`)

```json
{
  "apis": {
    "github": {
      "base_url": "https://api.github.com",
      "auth_type": "bearer",
      "auth_env": "GITHUB_TOKEN",
      "rate_limit": "5000/hour"
    }
  }
}
```

## Auth Types

| Type | How it works |
|------|-------------|
| `bearer` | `Authorization: Bearer $TOKEN` |
| `api-key` | Custom header with key |
| `query_param` | `?api_key=$TOKEN` in URL |
| `none` | No authentication |

## Related

- [200+ Free APIs](https://github.com/spinov001-art/awesome-free-apis-2026)
- [API Secrets Scanner](https://github.com/spinov001-art/api-secrets-scanner)



---

## Author

Built by Alex Spinov — production-grade web scrapers and data tools.

- [88+ scrapers on Apify](https://apify.com/knotless_cadence) | Email: **spinov001@gmail.com**

## License

MIT
