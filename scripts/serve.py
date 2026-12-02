#!/usr/bin/env python3
"""Serve the generated static site locally for preview.

Usage:
    python3 scripts/serve.py [--port 8000]
"""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class FastLocalHandler(SimpleHTTPRequestHandler):
    def address_string(self) -> str:
        return self.client_address[0]


def main() -> None:
    parser = argparse.ArgumentParser(description="Local preview server for Hareesh-Ravi.github.io")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    args = parser.parse_args()

    handler = functools.partial(FastLocalHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Serving {ROOT} at {url} (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
