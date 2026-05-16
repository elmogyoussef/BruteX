import hashlib
import itertools
import sys
import time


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
        print(f"[!] '{path}' not found.")
        sys.exit(1)


def password_strength(password):
    if len(password) < 6:
        return "Weak"

    if any(c.isdigit() for c in password) and any(c.isupper() for c in password):
        return "Strong"

    return "Medium"


def crack(target, algorithm, words, mode):
    attempts = 0
    start = time.time()

    # Brute Force (all attacks)
    if mode == "1":

        # Dictionary
        for word in words:
            attempts += 1

            if hash_word(word, algorithm) == target:
                return word, attempts, time.time() - start

        # Combination
        for w1, w2 in itertools.product(words, repeat=2):
            attempts += 1

            candidate = w1 + w2

            if hash_word(candidate, algorithm) == target:
                return candidate, attempts, time.time() - start

        # Mutation
        for word in words:
            candidates = [
                word + "123",
                word + "!",
                word.capitalize(),
            ]

            for candidate in candidates:
                attempts += 1

                if hash_word(candidate, algorithm) == target:
                    return candidate, attempts, time.time() - start

    # Dictionary attack
    elif mode == "2":
        for word in words:
            attempts += 1

            if hash_word(word, algorithm) == target:
                return word, attempts, time.time() - start

    # Combination attack
    elif mode == "3":
        for w1, w2 in itertools.product(words, repeat=2):
            attempts += 1

            candidate = w1 + w2

            if hash_word(candidate, algorithm) == target:
                return candidate, attempts, time.time() - start

    # Mutation attack
    elif mode == "4":
        for word in words:
            candidates = [
                word + "123",
                word + "!",
                word.capitalize(),
            ]

            for candidate in candidates:
                attempts += 1

                if hash_word(candidate, algorithm) == target:
                    return candidate, attempts, time.time() - start

    return None, attempts, time.time() - start


if __name__ == "__main__":
    words = load_wordlist("wordlist.txt")

    print(f"Wordlist: {len(words):,} entries")

    while True:
        print("\n1. Brute Force (All Attacks)")
        print("2. Dictionary Attack")
        print("3. Combination Attack")
        print("4. Mutation Attack")
        print("5. Exit")

        choice = input("\nChoose option: ").strip()

        if choice == "5":
            break

        target = input("Enter hash: ").strip().lower()

        algorithm = detect_hash(target)

        if algorithm is None:
            print("[!] Unknown hash length. MD5=32 chars, SHA-256=64 chars.")
            continue

        print(f"Algorithm: {algorithm.upper()}")

        plaintext, attempts, elapsed = crack(
            target,
            algorithm,
            words,
            choice
        )

        if plaintext:
            print(f"[+] Cracked: {plaintext}")
            print(f"[+] Password Strength: {password_strength(plaintext)}")

        else:
            print("[-] Not found.")

        print(f"Attempts: {attempts:,}")
        print(f"Time: {elapsed:.3f}s")