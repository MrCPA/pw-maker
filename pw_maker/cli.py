import argparse
import sys

from importlib.metadata import version as pkg_version

from .clipboard import copy_to_clipboard
from .config import create_config, load_config
from .generate import (
    build_pool,
    generate_passphrase,
    generate_password,
    passphrase_entropy,
    password_entropy,
)


EXCLUDE_CODES = {
    "A": "alpha",
    "U": "upper",
    "L": "lower",
    "D": "digits",
    "S": "special",
}


def positive_int(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {n}")
    return n


def exclusion_codes(value: str) -> str:
    bad = [c for c in value if c not in EXCLUDE_CODES]
    if bad:
        raise argparse.ArgumentTypeError(
            f"unknown exclusion code(s): {''.join(bad)}. "
            f"Valid codes: {', '.join(f'{k}={v}' for k, v in EXCLUDE_CODES.items())}"
        )
    return value


def make_parser(config: dict) -> argparse.ArgumentParser:
    # Shared flags for both modes
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "-n", "--count",
        type=positive_int,
        default=1,
        help="Number to generate",
    )
    common.add_argument("-c", "--clip", action="store_true", help="Copy to clipboard")
    common.add_argument("--entropy", action="store_true", help="Show entropy in bits")

    parser = argparse.ArgumentParser(
        prog="pw-maker",
        description="Generate passwords, PINs, and passphrases.",
        parents=[common],
    )
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {pkg_version('pw-maker')}",
    )
    sub = parser.add_subparsers(dest="command")

    # Password flags (on root parser)
    parser.add_argument(
        "-l", "--length",
        type=positive_int,
        default=int(config["length"]),
        help=f"Password length (default: {config['length']})",
    )
    parser.add_argument(
        "-x", "--exclude-classes",
        type=exclusion_codes,
        default="",
        metavar="CODES",
        help="Exclude character classes: A=alpha, U=upper, L=lower, D=digits, S=special (e.g. -xAS)",
    )
    parser.add_argument(
        "-e", "--exclude",
        type=str,
        default=config["exclude"],
        help="Exclude specific characters (for websites with bad password policies)",
    )

    # Config subcommand
    sub.add_parser("config", help="Create default config file")

    # Phrase subcommand
    phrase = sub.add_parser("phrase", help="Generate a passphrase", parents=[common])
    phrase.add_argument(
        "-w", "--words",
        type=positive_int,
        default=int(config["words"]),
        help=f"Number of words (default: {config['words']})",
    )
    phrase.add_argument(
        "-s", "--separator",
        type=str,
        default=config["separator"],
        help=f"Word separator (default: '{config['separator']}')",
    )

    return parser


def main() -> None:
    config = load_config()
    parser = make_parser(config)
    args = parser.parse_args()

    if args.command == "config":
        create_config()
        return

    if args.command == "phrase":
        results = [generate_passphrase(args.words, args.separator) for _ in range(args.count)]
        if args.entropy:
            bits, wl_size = passphrase_entropy(args.words)
            print(f"# {bits:.1f} bits of entropy ({args.words} words, {wl_size} wordlist)", file=sys.stderr)
    else:
        xc = args.exclude_classes
        try:
            pool, classes = build_pool(
                no_alpha="A" in xc,
                no_upper="U" in xc,
                no_lower="L" in xc,
                no_digits="D" in xc,
                no_special="S" in xc,
                exclude=args.exclude,
            )
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

        results = [
            generate_password(pool, classes, length=args.length)
            for _ in range(args.count)
        ]

        if args.entropy:
            bits = password_entropy(args.length, pool, classes)
            print(f"# {bits:.1f} bits of entropy ({len(pool)} chars in pool, length {args.length})", file=sys.stderr)

    output = "\n".join(results)
    print(output)

    if args.clip:
        try:
            copy_to_clipboard(output, config["clipboard"])
        except RuntimeError as e:
            print(f"Clipboard error: {e}", file=sys.stderr)
            sys.exit(1)
