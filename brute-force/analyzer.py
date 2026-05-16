import sys
import re
import subprocess
import threading
import io

if sys.platform == "win32":
    subprocess.run("", shell=True)
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  encoding="utf-8", errors="replace")

# ── ANSI ──────────────────────────────────────────────────────────────────────
R     = "\033[91m"
G     = "\033[92m"
Y     = "\033[93m"
C     = "\033[96m"
W     = "\033[97m"
DG    = "\033[90m"
M     = "\033[95m"
RESET = "\033[0m"
BOLD  = "\033[1m"

WORDLIST_PATH = "wordlist.txt"

BANNER = f"""{C}{BOLD}
█████╗ ███╗   ██╗ █████╗ ██╗  ██╗   ██╗███████╗███████╗██████╗
██╔══██╗████╗  ██║██╔══██╗██║  ╚██╗ ██╔╝╚════██║██╔════╝██╔══██╗
███████║██╔██╗ ██║███████║██║   ╚████╔╝     ██╔╝█████╗  ██████╔╝
██╔══██║██║╚██╗██║██╔══██║██║    ╚██╔╝     ██╔╝ ██╔══╝  ██╔══██╗
██║  ██║██║ ╚████║██║  ██║███████╗██║      ██║  ███████╗██║  ██║
╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝      ╚═╝  ╚══════╝╚═╝  ╚═╝{RESET}
{DG}           ┌─────────────────────────────────────────────┐
           │        PASSWORD STRENGTH ANALYZER v1.0      │
           │          strength check · wordlist intel     │
           └─────────────────────────────────────────────┘{RESET}
"""


def load_wordlist():
    try:
        with open(WORDLIST_PATH, "r", encoding="utf-8", errors="ignore") as f:
            return set(line.strip() for line in f if line.strip())
    except FileNotFoundError:
        return set()


def append_to_wordlist(password: str):
    with open(WORDLIST_PATH, "a", encoding="utf-8") as f:
        f.write(password + "\n")


def check_wordlist_bg(password: str, wordlist: set):
    if password not in wordlist:
        append_to_wordlist(password)



def analyze_strength(password: str) -> dict:
    score = 0
    tips = []

    has_lower  = bool(re.search(r"[a-z]", password))
    has_upper  = bool(re.search(r"[A-Z]", password))
    has_digit  = bool(re.search(r"\d", password))
    has_symbol = bool(re.search(r"[^a-zA-Z0-9]", password))
    length     = len(password)

    if length >= 8:
        score += 1
    else:
        tips.append("Use at least 8 characters")

    if length >= 12:
        score += 1
    elif length >= 8:
        tips.append("12+ characters makes it much stronger")

    if has_lower:
        score += 1
    else:
        tips.append("Add lowercase letters")

    if has_upper:
        score += 1
    else:
        tips.append("Add uppercase letters")

    if has_digit:
        score += 1
    else:
        tips.append("Add numbers")

    if has_symbol:
        score += 1
    else:
        tips.append("Add special characters (!, @, #, …)")

    return {"score": score, "max": 6, "tips": tips,
            "lower": has_lower, "upper": has_upper,
            "digit": has_digit, "symbol": has_symbol, "length": length}


def render_bar(score: int, max_score: int) -> str:
    filled = round((score / max_score) * 20)
    bar = "█" * filled + "░" * (20 - filled)
    if score <= 2:
        color = R
    elif score <= 4:
        color = Y
    else:
        color = G
    return f"{color}[{bar}]{RESET} {score}/{max_score}"


def strength_label(score: int) -> str:
    if score <= 2:
        return f"{R}{BOLD}WEAK{RESET}"
    elif score <= 4:
        return f"{Y}{BOLD}MODERATE{RESET}"
    else:
        return f"{G}{BOLD}STRONG{RESET}"


def tick(label: str, ok: bool) -> str:
    return f"  {G}✔{RESET} {label}" if ok else f"  {R}✘{RESET} {label}"


def main():
    print(BANNER)

    wordlist = load_wordlist()

    while True:
        try:
            password = input(f"{W}Enter password to analyze {DG}(or 'q' to quit){W}: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{DG}Bye.{RESET}")
            break

        if password.lower() == "q":
            print(f"{DG}Bye.{RESET}")
            break

        if not password:
            print(f"{Y}Please enter a non-empty password.\n{RESET}")
            continue

        result = analyze_strength(password)
        score  = result["score"]

        print(f"\n{C}{'─'*52}{RESET}")
        print(f"  Strength  : {strength_label(score)}")
        print(f"  Score     : {render_bar(score, result['max'])}")
        print(f"  Length    : {result['length']} characters")
        print(f"{C}{'─'*52}{RESET}")
        print(f"{W}  Checks:{RESET}")
        print(tick("Lowercase letters",   result["lower"]))
        print(tick("Uppercase letters",   result["upper"]))
        print(tick("Numbers",             result["digit"]))
        print(tick("Special characters",  result["symbol"]))
        print(tick("8+ characters",       result["length"] >= 8))
        print(tick("12+ characters",      result["length"] >= 12))

        if result["tips"]:
            print(f"\n{Y}  Tips to improve:{RESET}")
            for tip in result["tips"]:
                print(f"    {DG}→{RESET} {tip}")

        print(f"{C}{'─'*52}{RESET}\n")

        # Background wordlist check / update
        t = threading.Thread(target=check_wordlist_bg, args=(password, wordlist), daemon=True)
        t.start()
        t.join()  # wait so output doesn't interleave with next prompt

        wordlist.add(password)  # keep local set in sync


if __name__ == "__main__":
    main()
