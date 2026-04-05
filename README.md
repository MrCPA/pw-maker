# pw-maker

Generate passwords, PINs, and passphrases from the command line.

Uses `secrets` (CSPRNG) for all randomness. Guarantees at least one character
from each included character class when the password is long enough.

## Install

### uv (recommended)

```bash
uv tool install .
```

### pip

```bash
pip install .
```

### pipx

```bash
pipx install .
```

### Run without installing

```bash
# From the repo directory
python -m pw_maker

# Or from anywhere
PYTHONPATH=/path/to/pw-maker python -m pw_maker
```

## Usage

### Passwords

```bash
pw-maker                     # 16-char password, full charset
pw-maker -l 24               # 24 characters
pw-maker -l 32 -n 5          # 5 passwords, 32 chars each
pw-maker -xS                 # alphanumeric only (no symbols)
pw-maker -xAS                # digits only (it's a PIN)
pw-maker -l 6 -xAS           # 6-digit PIN
pw-maker -xUL                # digits + special only (no letters)
pw-maker --entropy            # show entropy bits on stderr
```

### Passphrases

```bash
pw-maker phrase               # 4-word passphrase
pw-maker phrase -w 6          # 6 words
pw-maker phrase -s '.'        # dot separator: "word.word.word.word"
pw-maker phrase --entropy     # show entropy
```

### Clipboard

```bash
pw-maker -c                   # generate and copy to clipboard
pw-maker -l 24 -c             # 24-char password, copied
```

## Character class exclusion

Use `-x` with one or more class codes, combined into a single string:

| Code | Removes              |
|------|----------------------|
| `A`  | All letters (A-Za-z) |
| `U`  | Uppercase (A-Z)      |
| `L`  | Lowercase (a-z)      |
| `D`  | Digits (0-9)         |
| `S`  | Symbols              |

Combine freely: `-xAS` removes letters and symbols, leaving digits only.
`-xUL` is equivalent to `-xA`.

### Excluding specific characters

```bash
pw-maker -e '{}[]<>'
```

Because some websites — built by people who apparently believe curly braces are
a security threat — will reject perfectly valid passwords containing certain
characters. Rather than fix their broken validation, they punt the problem to
you. This flag is here so you can comply with their dubious choices without
losing sleep over it.

## Configuration

Config file at `~/.config/pw-maker/config` (plain key=value, no sections):

```ini
# Clipboard backend: auto | x11 | wayland
# auto checks $WAYLAND_DISPLAY; falls back to x11
clipboard = auto

# Default password length
length = 16

# Default passphrase word count
words = 4

# Default passphrase separator
separator = -

# Characters to always exclude (for the websites mentioned above)
exclude =
```

Config sets defaults. Flags always override.

## Suggested aliases

```bash
alias pw='pw-maker -c'
alias pin='pw-maker -l 6 -xAS -c'
alias pinlong='pw-maker -l 8 -xAS -c'
alias phrase='pw-maker phrase -c'
```
