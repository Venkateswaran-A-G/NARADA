"""Make one request to the local fake server using the configured environment key."""

import os

from src.models.hosted import HostedClient


def main():
    try:
        client = HostedClient(
            base_url="http://127.0.0.1:9100/v1",
            model_name="demo",
            api_key=os.environ.get("NARADA_HOSTED_API_KEY", ""),
        )
        print(f"RETURNED_TEXT {client.chat('Say hello.')}")
    except (RuntimeError, ValueError) as exc:
        print(str(exc))


if __name__ == "__main__":
    main()
