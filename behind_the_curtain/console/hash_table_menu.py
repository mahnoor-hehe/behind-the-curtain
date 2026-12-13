"""
hash_table_menu.py - Console menu and self-checks for dsa/hash_table.py.
Game role: fast lookup of suspects by ID.
"""

from dsa.hash_table import HashTable, hash_key, MAX_LOAD
from console.helpers import print_title, ask, show_cost


def make_suspect_table():
    """Sample data: 5 suspects in 8 buckets."""
    suspects = HashTable(8)
    suspects.put("S01", "Clara Voss")
    suspects.put("S02", "Victor Hale")
    suspects.put("S03", "Ada Finch")
    suspects.put("S04", "Leo Marsh")
    suspects.put("S05", "Iris Kane")
    return suspects


def show_table(suspects):
    for index in range(suspects.capacity):
        print(f"  bucket {index:>2} : {suspects.bucket_text(index)}")
    print(f"  size={suspects.size}  capacity={suspects.capacity}"
          f"  load={suspects.load_factor():.2f}  collisions={suspects.count_collisions()}")


def run_menu():
    suspects = make_suspect_table()
    while True:
        print_title("HASH TABLE  |  suspects by ID")
        show_table(suspects)
        print("  Tip: key S09 lands in the same bucket as S01 (a collision),")
        print(f"       and the table doubles when the load goes above {MAX_LOAD}.")
        print("  1 put (add or update)   2 get   3 remove   4 contains   5 hash a key   0 back")
        choice = ask("Choose")
        if choice == "0":
            return
        suspects.counter.reset()
        if choice == "1":
            key = ask("Suspect ID")
            name = ask("Name")
            old_size = suspects.size
            old_capacity = suspects.capacity
            suspects.put(key, name)
            if suspects.capacity != old_capacity:
                print(f"  load went above {MAX_LOAD}: resized {old_capacity} -> "
                      f"{suspects.capacity} buckets and re-hashed every key")
            bucket = hash_key(key, suspects.capacity)
            if suspects.size == old_size:
                print("  that ID already existed, so its name was updated")
            elif suspects.bucket_length(bucket) > 1:
                print(f"  collision! {key} shares bucket {bucket} with another key (chained)")
            else:
                print(f"  {key} is in bucket {bucket}")
        elif choice == "2":
            print("  name: " + str(suspects.get(ask("Suspect ID"), "(no such ID)")))
        elif choice == "3":
            if suspects.remove(ask("Suspect ID")):
                print("  removed")
            else:
                print("  no such ID")
        elif choice == "4":
            print("  contains: " + str(suspects.contains(ask("Suspect ID"))))
        elif choice == "5":
            key = ask("Key")
            print(f"  hash_key('{key}', {suspects.capacity}) = bucket "
                  f"{hash_key(key, suspects.capacity)}")
            continue
        else:
            print("  Unknown choice.")
            continue
        show_cost(suspects.counter)


def run_checks(report):
    report.section("Hash table")
    table = HashTable(8)
    table.put("S01", "Clara")
    table.put("S02", "Victor")
    table.put("S03", "Ada")
    report.check("get finds values by key",
                 table.get("S01") == "Clara" and table.get("S03") == "Ada")
    report.check("get gives the default for a missing key",
                 table.get("S99") is None and table.get("S99", "?") == "?")
    table.put("S01", "Clara V.")
    report.check("put on an existing key updates it (size stays 3)",
                 table.get("S01") == "Clara V." and table.size == 3)
    report.check("contains", table.contains("S02") and not table.contains("S99"))

    report.check("hash_key gives the same bucket every time",
                 hash_key("S01", 8) == hash_key("S01", 8))
    in_range = True
    for n in range(200):
        bucket = hash_key("key" + str(n), 7)
        if bucket < 0 or bucket >= 7:
            in_range = False
    report.check("hash_key always gives a bucket from 0 to capacity - 1", in_range)

    report.check("S01 and S09 collide in an 8-bucket table",
                 hash_key("S01", 8) == hash_key("S09", 8))
    table.put("S09", "Leo")
    bucket = hash_key("S01", 8)
    report.check("colliding keys are chained in one bucket",
                 table.bucket_length(bucket) == 2 and table.count_collisions() == 1)
    report.check("both colliding keys can still be found",
                 table.get("S01") == "Clara V." and table.get("S09") == "Leo")
    report.check("remove the second key in a chain",
                 table.remove("S01") and table.get("S09") == "Leo" and table.size == 3)
    report.check("remove the first key in a chain",
                 table.remove("S09") and table.bucket_length(bucket) == 0)
    report.check("remove gives False for a missing key", not table.remove("S99"))

    small = HashTable(4)
    small.put("A", 1)
    small.put("B", 2)
    small.put("C", 3)                    # load 3/4 = 0.75, not above the limit
    report.check("no resize at load 0.75", small.capacity == 4)
    small.put("D", 4)                    # load 4/4 = 1.0 -> doubles
    report.check("resize doubles the buckets when load > 0.75", small.capacity == 8)
    report.check("every key is still found after re-hashing",
                 small.get("A") == 1 and small.get("B") == 2
                 and small.get("C") == 3 and small.get("D") == 4)
    report.check("keys() and values() return everything",
                 small.keys().size == 4 and small.values().size == 4)

    small.counter.reset()
    small.get("C")
    report.check("get compares only the keys in one bucket (O(1))",
                 small.counter.comparisons <= small.bucket_length(hash_key("C", 8)))
