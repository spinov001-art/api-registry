"""API Registry — Track and call all your APIs from one config file."""
import json, os, sys, argparse
from pathlib import Path
try:
    import httpx
except ImportError:
    import urllib.request
    httpx = None

DEFAULT_PATH = Path.home() / ".api-registry.json"

SAMPLE_REGISTRY = {
    "apis": {
        "github": {
            "base_url": "https://api.github.com",
            "auth_type": "bearer",
            "auth_env": "GITHUB_TOKEN",
            "rate_limit": "5000/hour",
            "docs": "https://docs.github.com/rest",
            "notes": "Use Accept: application/vnd.github.v3+json"
        },
        "devto": {
            "base_url": "https://dev.to/api",
            "auth_type": "api-key",
            "auth_header": "api-key",
            "auth_env": "DEVTO_API_KEY",
            "rate_limit": "30/30s",
            "docs": "https://developers.forem.com/api"
        }
    }
}

class APIRegistry:
    def __init__(self, path=None):
        self.path = Path(path or DEFAULT_PATH)
        if self.path.exists():
            self.data = json.loads(self.path.read_text())
        else:
            self.data = SAMPLE_REGISTRY
            self.save()
    
    def save(self):
        self.path.write_text(json.dumps(self.data, indent=2))
    
    def list(self):
        for name, api in self.data["apis"].items():
            auth = f"${api.get('auth_env','N/A')}"
            print(f"  {name:20} {api['base_url']:40} auth={auth}")
    
    def get_config(self, name):
        api = self.data["apis"].get(name)
        if not api:
            print(f"API '{name}' not found. Available: {', '.join(self.data['apis'].keys())}")
            sys.exit(1)
        
        headers = {}
        params = {}
        token = os.environ.get(api.get("auth_env", ""), "")
        
        if api.get("auth_type") == "bearer":
            headers["Authorization"] = f"Bearer {token}"
        elif api.get("auth_type") == "api-key":
            headers[api.get("auth_header", "X-API-Key")] = token
        elif api.get("auth_type") == "query_param":
            params[api.get("auth_param", "api_key")] = token
        
        return {"base_url": api["base_url"], "headers": headers, "params": params}
    
    def add(self, name, base_url, auth_type="none", auth_env="", notes=""):
        self.data["apis"][name] = {
            "base_url": base_url, "auth_type": auth_type,
            "auth_env": auth_env, "notes": notes
        }
        self.save()
        print(f"Added '{name}' → {base_url}")

def main():
    parser = argparse.ArgumentParser(description="API Registry")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("list", help="List all registered APIs")
    add_p = sub.add_parser("add", help="Add an API")
    add_p.add_argument("name"); add_p.add_argument("base_url")
    add_p.add_argument("--auth-type", default="none")
    add_p.add_argument("--auth-env", default="")
    call_p = sub.add_parser("call", help="Call an API endpoint")
    call_p.add_argument("name"); call_p.add_argument("endpoint")
    args = parser.parse_args()
    
    reg = APIRegistry()
    if args.cmd == "list": reg.list()
    elif args.cmd == "add": reg.add(args.name, args.base_url, args.auth_type, args.auth_env)
    elif args.cmd == "call":
        cfg = reg.get_config(args.name)
        url = cfg["base_url"] + args.endpoint
        if httpx:
            r = httpx.get(url, headers=cfg["headers"], params=cfg["params"])
            print(json.dumps(r.json(), indent=2))
        else:
            req = urllib.request.Request(url, headers=cfg["headers"])
            with urllib.request.urlopen(req) as r:
                print(json.dumps(json.loads(r.read()), indent=2))
    else: parser.print_help()

if __name__ == "__main__": main()
