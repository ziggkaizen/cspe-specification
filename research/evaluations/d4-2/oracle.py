"""Assessor-only PUBLIC PILOT checks; not a prospective hidden oracle."""
from copy import deepcopy
import unicodedata


def c02(data):
    for order in data:
        seen = set()
        for line in order:
            if len(line["products"]) != 1 or line["id"] in seen:
                return False
            seen.add(line["id"])
    return True


def c02_alt(data):
    return all(len({line["id"] for line in order}) == len(order)
               and all(len(line["products"]) == 1 for line in order)
               for order in data)


def c03(data):
    return data["active"] and data["moderator"] and not data["suspended"]


def c03_alt(data):
    return (data["active"], data["moderator"], data["suspended"]) == (True, True, False)


EDGES = {("DRAFT", "READY"), ("DRAFT", "CANCELLED"),
         ("READY", "SENT"), ("READY", "CANCELLED")}


def c06(data):
    if data[0]["status"] != "DRAFT":
        return False
    for snapshot in data:
        if snapshot["status"] == "SENT" and (snapshot["recipient"] is None or not snapshot["receipt"]):
            return False
    for prev, current in zip(data, data[1:]):
        a, b = prev["status"], current["status"]
        if a != b and (a, b) not in EDGES:
            return False
        if a == "SENT" and prev["recipient"] != current["recipient"]:
            return False
    return True


def c06_alt(data):
    allowed = {"DRAFT": {"DRAFT", "READY", "CANCELLED"},
               "READY": {"READY", "SENT", "CANCELLED"},
               "SENT": {"SENT"}, "CANCELLED": {"CANCELLED"}}
    if data[0]["status"] != "DRAFT":
        return False
    first_sent = None
    seen_sent = False
    state = "DRAFT"
    for snapshot in data:
        next_state = snapshot["status"]
        if next_state not in allowed[state]:
            return False
        if next_state == "SENT":
            recipient = snapshot["recipient"]
            if recipient is None or not snapshot["receipt"]:
                return False
            if seen_sent and recipient != first_sent:
                return False
            first_sent = recipient
            seen_sent = True
        state = next_state
    return True


REFERENCES = {"C02": (c02, c02_alt), "C03": (c03, c03_alt), "C06": (c06, c06_alt)}


def no_count(data):
    return all(len({line["id"] for line in order}) == len(order) for order in data)


def global_ids(data):
    ids = [line["id"] for order in data for line in order]
    return c02(data) and len(set(ids)) == len(ids)


def no_product_reuse(data):
    products = [p for order in data for line in order for p in line["products"]]
    return c02(data) and len(set(products)) == len(products)


def no_id_uniqueness(data):
    return all(len(line["products"]) == 1 for order in data for line in order)


def c06_mutant(data, mode):
    # Each variant omits/changes one defined semantic distinction.
    if mode == "non_sent_fields" and any(s["status"] != "SENT" and (s["recipient"] is not None or s["receipt"]) for s in data):
        return False
    if mode == "unchanged_ready" and any(a["status"] == b["status"] == "READY" for a, b in zip(data,data[1:])):
        return False
    if mode != "initial" and data[0]["status"] != "DRAFT":
        return False
    for snapshot in (data[-1:] if mode == "endpoint" else data):
        if snapshot["status"] == "SENT":
            recipient = snapshot["recipient"]
            if (not recipient if mode == "truthiness" else recipient is None) or not snapshot["receipt"]:
                return False
    for prev, current in zip(data, data[1:]):
        a, b = prev["status"], current["status"]
        extra = {"direct": {("DRAFT", "SENT")},
                 "cancelled": {("CANCELLED", "READY")}}.get(mode, set())
        if a != b and (a, b) not in EDGES | extra:
            return False
        if a == "SENT" and mode != "recipient":
            left, right = prev["recipient"], current["recipient"]
            if mode == "recipient_casefold":
                left, right = left.lower(), right.lower()
            if mode == "recipient_normalize":
                left, right = (unicodedata.normalize("NFC", x) for x in (left,right))
            if left != right:
                return False
    return True


MUTANTS = {
    "C02": {"no_count": no_count, "global_ids": global_ids,
            "no_product_reuse": no_product_reuse, "no_id_uniqueness": no_id_uniqueness,
            "casefold_ids": lambda data: c02(data) and all(len({x["id"].lower() for x in o}) == len(o) for o in data),
            "normalize_ids": lambda data: c02(data) and all(len({unicodedata.normalize("NFC", x["id"]) for x in o}) == len(o) for o in data),
            "nonempty_ids": lambda data: c02(data) and all(x["id"] for o in data for x in o),
            "nonempty": lambda data: c02(data) and all(data),
            "at_least_one": lambda data: all(len({x["id"] for x in o}) == len(o)
                                             and all(x["products"] for x in o) for o in data)},
    "C03": {"or": lambda d: (d["active"] or d["moderator"]) and not d["suspended"],
            "ignore_suspension": lambda d: d["active"] and d["moderator"],
            "ignore_active": lambda d: d["moderator"] and not d["suspended"],
            "ignore_role": lambda d: d["active"] and not d["suspended"],
            "deny_all": lambda d: False},
    "C06": {m: (lambda d, m=m: c06_mutant(d, m)) for m in
            ("initial", "endpoint", "truthiness", "direct", "cancelled", "recipient", "non_sent_fields", "unchanged_ready", "recipient_casefold", "recipient_normalize")},
}


def check(function, vectors):
    results = []
    for vector in vectors:
        data = deepcopy(vector["data"])
        original = deepcopy(data)
        try:
            actual = function(data)
            passed = type(actual) is bool and actual == vector["expected"] and data == original
        except Exception:
            passed = False
        results.append((vector["id"], passed))
    return results
