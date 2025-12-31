#!/usr/bin/env python3
"""
API Key Generator for TAS Customer Profile Assistant
Generates a secure random API key for use with the microservice
"""
import secrets
import string
import argparse
from pathlib import Path


def generate_api_key(length: int = 32) -> str:
    """
    Generate a secure random API key

    Args:
        length: Length of the API key (default: 32)

    Returns:
        Secure random API key string
    """
    # Use URL-safe characters for the API key
    alphabet = string.ascii_letters + string.digits + '-_'
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_multiple_keys(count: int = 5, length: int = 32) -> list[str]:
    """
    Generate multiple API keys

    Args:
        count: Number of keys to generate
        length: Length of each key

    Returns:
        List of API keys
    """
    return [generate_api_key(length) for _ in range(count)]


def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(
        description="Generate secure API keys for TAS Customer Profile Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_api_key.py                    # Generate one 32-char key
  python generate_api_key.py -l 64             # Generate one 64-char key
  python generate_api_key.py -c 3              # Generate 3 keys
  python generate_api_key.py -c 5 -l 48        # Generate 5 keys of 48 chars each
  python generate_api_key.py --env             # Generate and show .env format
        """
    )

    parser.add_argument(
        '-l', '--length',
        type=int,
        default=32,
        help='Length of the API key (default: 32)'
    )

    parser.add_argument(
        '-c', '--count',
        type=int,
        default=1,
        help='Number of keys to generate (default: 1)'
    )

    parser.add_argument(
        '--env',
        action='store_true',
        help='Output in .env file format'
    )

    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Only output the key(s), no additional text'
    )

    args = parser.parse_args()

    if args.count == 1:
        key = generate_api_key(args.length)
        if args.quiet:
            print(key)
        elif args.env:
            print(f"API_KEY={key}")
        else:
            print(f"Generated API Key: {key}")
            print(f"Length: {len(key)} characters")
            if not args.env:
                print("\nAdd to your .env file:")
                print(f"API_KEY={key}")
                print("\nOr set as environment variable:")
                print(f"export API_KEY=\"{key}\"")
    else:
        keys = generate_multiple_keys(args.count, args.length)
        if args.quiet:
            for key in keys:
                print(key)
        elif args.env:
            print("# Multiple API Keys")
            for i, key in enumerate(keys, 1):
                print(f"API_KEY_{i}={key}")
        else:
            print(f"Generated {args.count} API Keys:")
            print("=" * 50)
            for i, key in enumerate(keys, 1):
                print("2d")
                if not args.env:
                    print("\nAdd to your .env file:")
                    print("# Multiple API Keys")
                    for j, k in enumerate(keys, 1):
                        print(f"API_KEY_{j}={k}")
                    print("\nOr set as environment variables:")
                    for j, k in enumerate(keys, 1):
                        print(f"export API_KEY_{j}=\"{k}\"")


if __name__ == "__main__":
    main()
