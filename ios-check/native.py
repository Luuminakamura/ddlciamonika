# coding: utf-8
from __future__ import unicode_literals
import json, os, binascii, time, threading

_current = None
_mutex = threading.Lock()
def symbols():
    import ctypes as c
    h = c.CDLL(None)
    h.cl_start.argtypes = [c.c_char_p, c.c_char_p]
    h.cl_start.restype = c.c_int32
    h.cl_poll.argtypes = [c.c_char_p]
    h.cl_poll.restype = c.c_void_p
    h.cl_cancel.argtypes = [c.c_char_p]
    h.cl_drop.argtypes = [c.c_char_p]
    h.cl_drop.restype = None
    h.cl_free.argtypes = [c.c_void_p]
    h.cl_free.restype = h.cl_cancel.restype = None
    return h

def interrupt():
    key = _current
    if key:
        symbols().cl_cancel(key)

def call(op, pause=time.sleep, lang="en", **fields):
    global _current
    if not _mutex.acquire(False):
        return {"error":"busy"}
    try:
        import ctypes
        api = symbols()
        key = binascii.hexlify(os.urandom(16))
        raw = json.dumps(dict(fields, op=op, lang=lang), ensure_ascii=True).encode("ascii")
        if not api.cl_start(key, raw):
            return {"error":"busy"}
        _current = key
        deadline = time.time() + (62 if op == "network" else 180)
        while True:
            ptr = api.cl_poll(key)
            if ptr:
                _current = None
                try:
                    return json.loads(ctypes.string_at(ptr).decode("utf8"))
                finally:
                    api.cl_free(ptr)
            if time.time() > deadline:
                return {"error":"timeout"}
            pause(0.08)
    except (AttributeError, ImportError, OSError, ValueError):
        return {"error":"native"}
    finally:
        if _current is not None:
            api.cl_drop(_current)
        _current = None
        _mutex.release()

def visits(root):
    name = os.path.join(root,"probe.json")
    count = 0
    if os.path.exists(name):
        with open(name,"rb") as f:
            count = int(json.loads(f.read(64))["count"])
    with open(name+".tmp","wb") as f:
        f.write(json.dumps({"count":count+1}).encode("ascii"))
    os.rename(name+".tmp",name)
    return count+1
