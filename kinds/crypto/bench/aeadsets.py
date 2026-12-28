"""aeadsets.py: which answers a board owes for an AEAD configuration that takes only some of a primitive's key, nonce and tag
lengths: kat_aead.c and main_aead.c leave the others out. One rule for run-crypto.py (as a run comes in) and
cryptorecords.py (from the run files). e: a primitive of build/gen/kat_aead_expected.json."""
import hashlib


def nonce_takes(lens):
    """lens as a run file has them: the lengths up to 31 bytes, and "longer" for every longer one"""
    return lambda n: n in lens if n < 32 else "longer" in lens


def sets(e, key_lens, nonce_lens, tag_lens):
    """the board's five sets in their order, each {name, source, vectors, fold} for exactly the cases the library takes"""
    if "by_keys" not in e:              # ChaCha20-Poly1305: one key length, one nonce length
        return e["sets"]
    have = sorted(set(key_lens) & {k for x in e["by_keys"] for k in x["key_lens"]})
    ours = next((x["sets"] for x in e["by_keys"] if sorted(x["key_lens"]) == have), None)
    if ours is None:
        raise ValueError(f"no expected answers for key lengths {key_lens}")
    takes = nonce_takes(nonce_lens)
    rows = [bytes.fromhex(c["answer"]) for c in e["stored"] if c["key_len"] in have and takes(c["nonce_len"]) and c.get("tag_len", 16) in tag_lens]
    first = dict(e["sets"][0], vectors=len(rows), fold=hashlib.sha256(b"".join(rows)).hexdigest())
    return [first] + [dict(a, **b) for a, b in zip(e["sets"][1:], ours)]


def timed(e, key_lens, ctx_bytes, stream_bytes):
    """the timed operations the configuration has: of its key lengths, a key setup and a streamed form where it has one"""
    return {op: x for op, x in e["timed"].items() if x["key_bytes"] in key_lens
            and not (op.startswith("setup") and not ctx_bytes) and not (op.startswith("stream") and not stream_bytes)}


def folds(x, version):
    """the (calls, fold) a timed operation x may have: its own, and in the images that time long calls (main_aead.c's
    AEAD_LONG, result version 2) those of its first two calls, where one took more than 2^24 cycles"""
    return [(x["calls"], x["fold"])] + ([(2, x["fold_of_2"])] if version == 2 and "fold_of_2" in x else [])
