import hashlib
import threading
import time
import sys
import select
from concurrent.futures import ThreadPoolExecutor, as_completed

input_hash = str(input("HASH PLEASE:"))
salt = str(input("Enter Salt: "))
salt_location = str(input("Salt location(Begin or end?) please type [f] for front and [e] for end!!! [n] for no salt!"))
wordlist_path = "/usr/share/wordlists/rockyou.txt"

found = threading.Event()
counter_lock = threading.Lock()
total_tested = 0
start_time = time.time()


def check_password_batch(words_batch):
    global total_tested

    for word in words_batch:
        if found.is_set():
            return None

        word = word.strip()
        if salt_location == "e":
            encoded = (word + salt).encode("utf-8")
        elif salt_location == "f":
            encoded = (word + salt).encode("utf-8")
        elif salt_location == "n":
            encoded = (word).encode("utf-8")
        else:
          print("Salt error!\nplease choose valid salt response!")
          exit(1)
        digest = hashlib.sha256(encoded).hexdigest()

        with counter_lock:
            total_tested += 1

        if digest == input_hash:
            found.set()
            return word

    return None


def chunked(iterable, size):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def status_listener():
    global total_tested
    while not found.is_set():
        # Check if user pressed something
        if select.select([sys.stdin], [], [], 0.1)[0]:
            key = sys.stdin.readline().strip()
            if key.lower() == "s":
                elapsed = time.time() - start_time
                with counter_lock:
                    tested = total_tested
                speed = tested / elapsed if elapsed > 0 else 0
                print("\n--- STATUS ---")
                print(f"Tested: {tested:,}")
                print(f"Elapsed: {elapsed:.2f} sec")
                print(f"Speed: {speed:,.0f} H/s")
                print("--------------\n")


def main():
    print("Press 's' + Enter anytime for status...\n")

    threading.Thread(target=status_listener, daemon=True).start()

    with open(wordlist_path, "r", encoding="latin-1") as f:
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = []

            for batch in chunked(f, 10000):
                futures.append(executor.submit(check_password_batch, batch))

            for future in as_completed(futures):
                result = future.result()
                if result:
                    elapsed = time.time() - start_time
                    print(f"\n[+] Found password: {result}")
                    print(f"[+] Total tested: {total_tested:,}")
                    print(f"[+] Time: {elapsed:.2f} sec")
                    return

    print("[-] Password not found")


if __name__ == "__main__":
    main()
