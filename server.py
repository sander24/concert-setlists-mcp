#!/usr/bin/env python3
"""Run the MCP server from a repo checkout.

Claude Desktop configs, the evals and the smoke test start this file. Installed as a
package, the same server runs as the `concert-setlists-mcp` command.
"""

from concert_setlists_mcp.server import main

if __name__ == "__main__":
    main()
