import math
import secrets
import string
from importlib.resources import files


UPPER = string.ascii_uppercase
LOWER = string.ascii_lowercase
DIGITS = string.digits
SPECIAL = "!@#$%^&*()-_=+[]{}|;:,.<>?/~"


def build_pool(
    no_alpha: bool = False,
    no_upper: bool = False,
    no_lower: bool = False,
    no_digits: bool = False,
    no_special: bool = False,
    exclude: str = "",
) -> tuple[list[str], dict[str, str]]:
    """Build the character pool and return (pool, classes_included).

    classes_included maps class name -> chars for guarantee logic.
    """
    classes = {}
    if not no_alpha and not no_upper:
        classes["upper"] = UPPER
    if not no_alpha and not no_lower:
        classes["lower"] = LOWER
    if not no_digits:
        classes["digits"] = DIGITS
    if not no_special:
        classes["special"] = SPECIAL

    pool_str = "".join(classes.values())
    if exclude:
        pool_str = "".join(c for c in pool_str if c not in exclude)
        classes = {
            name: "".join(c for c in chars if c not in exclude)
            for name, chars in classes.items()
        }
        classes = {name: chars for name, chars in classes.items() if chars}

    if not pool_str:
        raise ValueError("No characters left in pool. You excluded everything.")

    return list(pool_str), classes


def generate_password(pool: list[str], classes: dict[str, str], length: int = 16) -> str:
    if length < len(classes):
        return "".join(secrets.choice(pool) for _ in range(length))

    # Guarantee at least one character from each included class
    guaranteed = [secrets.choice(list(chars)) for chars in classes.values()]
    remaining = [secrets.choice(pool) for _ in range(length - len(guaranteed))]
    result = guaranteed + remaining
    secrets.SystemRandom().shuffle(result)
    return "".join(result)


def generate_passphrase(words: int = 4, separator: str = "-") -> str:
    wordlist = _load_wordlist()
    return separator.join(secrets.choice(wordlist) for _ in range(words))


def password_entropy(length: int, pool: list[str], classes: dict[str, str]) -> float:
    """Compute entropy accounting for the guarantee logic."""
    pool_size = len(pool)
    if pool_size <= 0:
        return 0.0
    num_classes = len(classes)
    if length < num_classes or num_classes == 0:
        return length * math.log2(pool_size)
    # Guaranteed slots: each drawn from its class
    guaranteed_bits = sum(math.log2(len(chars)) for chars in classes.values() if len(chars) > 1)
    # Remaining slots: drawn from full pool
    remaining_bits = (length - num_classes) * math.log2(pool_size)
    # Shuffle permutation doesn't reduce entropy (reordering a sequence
    # of independently drawn values preserves the total information)
    return guaranteed_bits + remaining_bits


def passphrase_entropy(words: int) -> tuple[float, int]:
    """Return (entropy_bits, wordlist_size)."""
    wl = _load_wordlist()
    return words * math.log2(len(wl)), len(wl)


_wordlist_cache: list[str] | None = None


def _load_wordlist() -> list[str]:
    global _wordlist_cache
    if _wordlist_cache is not None:
        return _wordlist_cache
    wordlist_file = files("pw_maker").joinpath("wordlist.txt")
    text = wordlist_file.read_text()
    _wordlist_cache = [w.strip() for w in text.splitlines() if w.strip()]
    return _wordlist_cache
