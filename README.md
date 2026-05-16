# BruteX – Password Hash Cracking Simulator

BruteX is an educational cybersecurity tool that demonstrates how hashed passwords 
can be attacked using real-world techniques. It automatically detects whether a given 
hash is MD5 or SHA-256, then attempts to recover the original plaintext using four 
attack strategies:

- 🔤 Dictionary Attack – tests passwords from a wordlist
- 🔗 Combination Attack – combines wordlist entries
- 🔀 Mutation Attack – generates variations of candidates
- 💥 Brute Force Mode – exhaustive character-space search

If a match is found, BruteX reveals the plaintext password, evaluates its strength, 
and displays performance metrics (attempts made & time elapsed).

> ⚠️ For educational and authorized use only. Built as part of an Introduction to 
> Cybersecurity course at AAST.
