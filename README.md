# randpass

[![CI](https://github.com/synt2x/randpass/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/randpass/actions/workflows/ci.yml)

**English** · [Русский](README.ru.md)

🔐 A tiny CLI that generates strong random passwords, numeric PINs and memorable passphrases. It uses Python's `secrets` module — never `random` — and has **zero dependencies**.

## ✨ Features

- 🔑 secure passwords with lowercase, uppercase, digits and symbols
- ✅ at least one character from every class, guaranteed when the length allows
- 📟 numeric PINs that never start with zero
- 📚 passphrases made of 256 built-in short English words
- 🔢 print several passwords at once with `--count`
- 🌊 read lengths from stdin when piped
- 📦 one file, Python 3.10+, standard library only

## 🚀 Install

Python 3.10+ is required. There is nothing else to install.

### pipx

```bash
pipx install git+https://github.com/synt2x/randpass.git
randpass --version
```

From a local clone:

```bash
git clone https://github.com/synt2x/randpass.git
cd randpass
pipx install .
```

### Standalone script

```bash
chmod +x randpass.py
./randpass.py --help
```

Or copy it somewhere on your `PATH`:

```bash
chmod +x randpass.py
cp randpass.py ~/.local/bin/randpass
randpass 24
```

## 🧪 Usage

```bash
randpass                     # 20-character password
randpass 32 --no-symbols     # letters and digits only
randpass --pin 6             # 6-digit PIN
randpass --words 4 --count 5 # five 4-word passphrases
```

More examples:

```bash
randpass --pin               # 4-digit PIN (default length)
randpass 8 --count 10        # ten 8-character passwords
randpass --words 5           # passphrase with five words
randpass --version
```

### ⚙️ Options

| Option | Meaning |
| --- | --- |
| `N` | password length, default `20`; with `--pin` it is the number of digits, default `4` |
| `--no-symbols` | use only letters and digits |
| `--pin` | generate only digits, no leading zero |
| `--words K` | generate a passphrase of `K` words joined by `-` |
| `--count M` | print `M` passwords, default `1` |
| `--version` | print the version and exit |

`N` must be at least `4`. `--pin` and `--words` cannot be combined, and `N` cannot be combined with `--words`. `--no-symbols` is implied by `--pin`.

### 🔀 Piped input

`randpass` is not a text filter, but when `N` is omitted and stdin is piped, it treats every whitespace-separated number as a requested length:

```bash
printf '12\n24\n32\n' | randpass
```

Empty piped input falls back to the normal default. On a terminal, `randpass` never waits for stdin.

## 🚦 Exit codes

| Code | Meaning |
| --- | --- |
| `0` | passwords were printed |
| `2` | bad invocation or invalid length/count (message on stderr) |

Examples of exit code `2`: `randpass 3`, `randpass --pin 3`, `randpass --count 0`, `randpass --words 0`, `randpass --pin --words 3`, non-numeric stdin.

## 🔒 Security notes

- 🎲 randomness comes only from `secrets.choice` and `secrets.randbelow`;
- 🧩 characters are shuffled with Fisher-Yates driven by `secrets.randbelow`;
- 🚫 no network access, no configuration files, no temporary files;
- 🧠 passwords are printed to stdout and are never written to disk;
- 📚 each passphrase word adds 8 bits of entropy (`log2(256)`).

For a 20-character password with all four classes the search space is about 128 bits. A 6-digit PIN is convenient, not strong — use it only where a PIN is required.

## 🧰 Development

```bash
make test          # python -m pytest -q
make install       # editable install into the current environment
```

Or directly:

```bash
python -m pytest -q
python randpass.py --help
```

The test suite covers the happy paths, class guarantees, PIN rules, passphrase length, piped input and the main error cases.

## 📄 License

MIT. See [LICENSE](LICENSE).
