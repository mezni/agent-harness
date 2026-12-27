from agent_platform.platform.client_context import (
    ClientContextResolver,
)


def main() -> None:
    resolver = ClientContextResolver()

    context = resolver.resolve("client-alpha")

    print("\n=== CLIENT CONTEXT RESOLUTION ===")
    print(f"Client ID: {context.client_id}")
    print("\nBusiness Rules:")
    print(context.rules)


if __name__ == "__main__":
    main()
