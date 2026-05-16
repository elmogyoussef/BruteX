import hashlib
import itertools
import sys
import time
import subprocess

if sys.platform == "win32":
    subprocess.run("", shell=True)

# ── ANSI ─────────────────────────────────────────────────────────────────────
R     = "\033[91m"
G     = "\033[92m"
Y     = "\033[93m"
C     = "\033[96m"
W     = "\033[97m"
DG    = "\033[90m"
M     = "\033[95m"
RESET = "\033[0m"
BOLD  = "\033[1m"

BANNER = f"""{R}{BOLD}
██████╗ ██████╗ ██╗   ██╗████████╗███████╗██╗  ██╗
██╔══██╗██╔══██╗██║   ██║╚══██╔══╝██╔════╝╚██╗██╔╝
██████╔╝██████╔╝██║   ██║   ██║   █████╗   ╚███╔╝
██╔══██╗██╔══██╗██║   ██║   ██║   ██╔══╝   ██╔██╗
██████╔╝██║  ██║╚██████╔╝   ██║   ███████╗██╔╝ ██╗
╚═════╝ ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚══════╝╚═╝  ╚═╝{RESET}
{DG}           ┌─────────────────────────────────────────────┐
           │   ADVANCED HASH CRACKING FRAMEWORK v2.0    │
           │         md5 · sha256 · multi-vector         │
           └─────────────────────────────────────────────┘{RESET}
{R}          ▓▓  AUTHORIZED PENETRATION TESTING USE ONLY  ▓▓{RESET}
"""

SEP   = f"{DG}{'━' * 62}{RESET}"
SEP_S = f"{DG}{'─' * 62}{RESET}"


# ── Core logic (unchanged) ────────────────────────────────────────────────────

def detect_hash(h):
    if len(h) == 32: return "md5"
    if len(h) == 64: return "sha256"
    return None


def hash_word(word, algorithm):
    if algorithm == "md5":
        return hashlib.md5(word.encode()).hexdigest()
    if algorithm == "sha256":
        return hashlib.sha256(word.encode()).hexdigest()


def load_wordlist(path):
    try:
        with open(path) as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"\n{R}[!] FATAL: Wordlist '{path}' not found.{RESET}")
        sys.exit(1)


def password_strength(password):
    if len(password) < 6:
        return "Weak"
    if any(c.isdigit() for c in password) and any(c.isupper() for c in password):
        return "Strong"
    return "Medium"


# ── Progress display ──────────────────────────────────────────────────────────

def _progress(mode_name, attempts, start):
    elapsed = time.time() - start
    speed = int(attempts / elapsed) if elapsed > 0 else 0
    line = (
        f"{Y}[~]{RESET} {DG}MODE:{RESET} {C}{mode_name:<12}{RESET}  "
        f"{DG}ATTEMPT:{RESET} {W}{attempts:>9,}{RESET}  "
        f"{DG}SPEED:{RESET} {G}{speed:>7,}/s{RESET}  "
        f"{DG}TIME:{RESET} {W}{elapsed:>6.2f}s{RESET}"
    )
    print(f"\r{line}   ", end="", flush=True)


# ── Crack engine (logic unchanged, progress injected) ─────────────────────────

def crack(target, algorithm, words, mode):
    attempts = 0
    start = time.time()

    if mode == "1":
        for word in words:
            attempts += 1
            if attempts % 150 == 0:
                _progress("BRUTE-FORCE", attempts, start)
            if hash_word(word, algorithm) == target:
                print()
                return word, attempts, time.time() - start

        for w1, w2 in itertools.product(words, repeat=2):
            attempts += 1
            if attempts % 150 == 0:
                _progress("BRUTE-FORCE", attempts, start)
            candidate = w1 + w2
            if hash_word(candidate, algorithm) == target:
                print()
                return candidate, attempts, time.time() - start

        for word in words:
            candidates = [word + "123", word + "!", word.capitalize()]
            for candidate in candidates:
                attempts += 1
                if attempts % 150 == 0:
                    _progress("BRUTE-FORCE", attempts, start)
                if hash_word(candidate, algorithm) == target:
                    print()
                    return candidate, attempts, time.time() - start

    elif mode == "2":
        for word in words:
            attempts += 1
            if attempts % 150 == 0:
                _progress("DICTIONARY", attempts, start)
            if hash_word(word, algorithm) == target:
                print()
                return word, attempts, time.time() - start

    elif mode == "3":
        for w1, w2 in itertools.product(words, repeat=2):
            attempts += 1
            if attempts % 150 == 0:
                _progress("COMBINATION", attempts, start)
            candidate = w1 + w2
            if hash_word(candidate, algorithm) == target:
                print()
                return candidate, attempts, time.time() - start

    elif mode == "4":
        for word in words:
            candidates = [word + "123", word + "!", word.capitalize()]
            for candidate in candidates:
                attempts += 1
                if attempts % 150 == 0:
                    _progress("MUTATION", attempts, start)
                if hash_word(candidate, algorithm) == target:
                    print()
                    return candidate, attempts, time.time() - start

    print()
    return None, attempts, time.time() - start


# ── UI helpers ────────────────────────────────────────────────────────────────

def show_menu():
    print(f"\n{SEP}")
    print(f"  {DG}SELECT ATTACK MODE{RESET}")
    print(SEP)
    print(f"  {R}[1]{RESET}  {W}BRUTE FORCE      {DG}▶{RESET}  All Attack Vectors Combined")
    print(f"  {R}[2]{RESET}  {W}DICTIONARY       {DG}▶{RESET}  Wordlist-Based Attack")
    print(f"  {R}[3]{RESET}  {W}COMBINATION      {DG}▶{RESET}  Word Permutation Attack")
    print(f"  {R}[4]{RESET}  {W}MUTATION         {DG}▶{RESET}  Rule-Based Mutation Attack")
    print(f"  {DG}[5]  EXIT             ▶  Terminate Session{RESET}")
    print(SEP)


def strength_color(s):
    return {
        "Weak":   f"{R}WEAK{RESET}",
        "Medium": f"{Y}MEDIUM{RESET}",
        "Strong": f"{G}STRONG{RESET}",
    }.get(s, s)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(BANNER)

    boot_steps = [
        "Loading cryptographic modules  ",
        "Initializing hash engines      ",
        "Verifying attack modules       ",
        "Mounting wordlist              ",
    ]
    for step in boot_steps:
        print(f"  {C}[*]{RESET} {step}", end="", flush=True)
        time.sleep(0.18)
        print(f" {G}[  OK  ]{RESET}")

    words = load_wordlist("wordlist.txt")

    print(f"\n  {G}[+]{RESET} Wordlist loaded  : {W}{len(words):,}{RESET} entries")
    print(f"  {G}[+]{RESET} Session started  : {W}{time.strftime('%Y-%m-%d %H:%M:%S')}{RESET}")
    print(f"  {Y}[!]{RESET} {Y}All activity is logged. Authorized use only.{RESET}")

    while True:
        show_menu()

        choice = input(f"\n{R}brutex{RESET}{DG}@shell{RESET}{W} ~# {RESET}").strip()

        if choice == "5":
            print(f"\n{DG}[*] Flushing session data...{RESET}")
            time.sleep(0.3)
            print(f"{DG}[*] Terminating BRUTEX. Goodbye.{RESET}\n")
            break

        if choice not in ("1", "2", "3", "4"):
            print(f"\n  {R}[!] Invalid option. Select 1–5.{RESET}")
            continue

        target = input(f"\n  {C}[>]{RESET} TARGET HASH  : ").strip().lower()

        algorithm = detect_hash(target)

        if algorithm is None:
            print(f"\n  {R}[!] Unknown hash type. MD5 = 32 chars | SHA-256 = 64 chars{RESET}")
            continue

        mode_labels = {
            "1": "BRUTE FORCE",
            "2": "DICTIONARY",
            "3": "COMBINATION",
            "4": "MUTATION",
        }

        print(f"\n{SEP_S}")
        print(f"  {DG}ALGORITHM   :{RESET} {W}{algorithm.upper()}{RESET}")
        print(f"  {DG}ATTACK MODE :{RESET} {W}{mode_labels[choice]}{RESET}")
        print(f"  {DG}TARGET HASH :{RESET} {Y}{target[:48]}{'…' if len(target) > 48 else ''}{RESET}")
        print(SEP_S)
        print(f"\n  {R}[!] INITIATING ATTACK — STAND BY...{RESET}\n")
        time.sleep(0.35)

        try:
            plaintext, attempts, elapsed = crack(target, algorithm, words, choice)
        except KeyboardInterrupt:
            print(f"\n\n  {Y}[!] Attack interrupted by user.{RESET}\n")
            continue

        print(SEP)

        if plaintext:
            strength = password_strength(plaintext)
            print(f"\n  {G}╔══════════════════════════════════════════════════════╗{RESET}")
            print(f"  {G}║  [✓] HASH CRACKED SUCCESSFULLY                      ║{RESET}")
            print(f"  {G}╚══════════════════════════════════════════════════════╝{RESET}")
            print(f"\n  {DG}PLAINTEXT   :{RESET} {G}{BOLD}{plaintext}{RESET}")
            print(f"  {DG}STRENGTH    :{RESET} {strength_color(strength)}")
            print(f"  {DG}ATTEMPTS    :{RESET} {W}{attempts:,}{RESET}")
            print(f"  {DG}ELAPSED     :{RESET} {W}{elapsed:.3f}s{RESET}")
            print(f"  {DG}ALGORITHM   :{RESET} {W}{algorithm.upper()}{RESET}")
        else:
            print(f"\n  {R}[✗] TARGET HASH : UNCRACKED{RESET}")
            print(f"  {DG}[i] Exhausted {W}{attempts:,}{DG} candidates in {W}{elapsed:.3f}s{RESET}")
            print(f"  {Y}[!] Try a larger wordlist or a different attack mode.{RESET}")

        print()
