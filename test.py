"""Run with python test.py. The two observations are scripted fixtures."""
import sys
import json
from types import SimpleNamespace as NS, ModuleType
from pathlib import Path

class Return:
    def __init__(self, value):
        self.calldata = value

def consensus(leader, validator):
    result = leader()
    assert validator(Return(result)), "DISAGREEMENT"
    return result

def rejects(fn, reason):
    try:
        fn()
    except Exception as e:
        assert reason in str(e), e
        return
    raise AssertionError(reason)

m = sys.modules["genlayer"] = ModuleType("genlayer")
m.TreeMap = dict
m.gl = NS(Contract=object, message=NS(sender_address="Bob"),
          public=NS(write=lambda f:f, view=lambda f:f),
          vm=NS(Return=Return, run_nondet_unsafe=consensus),
          nondet=NS(exec_prompt=lambda *a, **k: next(outputs)))
import contract as c
example = json.loads(Path(__file__).with_name("example.json").read_text())
b = c.TapCeiling()
b.days = {}
start = lambda: b.open_day(*example["open"]["args"])
fixed = dict(clock="FIXED",routes="CHANGE")
rolling = dict(clock="ROLLING",routes="CHANGE")
outputs = iter([fixed, rolling])
rejects(start, "DISAGREEMENT")
outputs = iter([dict(clock="UNKNOWN",routes="ANY")]*2)
rejects(start, "INCOMPLETE_RULE")
assert not b.days
outputs = iter([fixed]*2)
start()
rejects(lambda:b.board("day1",0,'[[1,"A"],[1,"B"]]'),"TIME")
b.board(*example["board"]["args"])
d = json.loads(b.inspect("bob","day1"))
assert [r[2] for r in d["trips"]] == [250,0,250,100]
assert d["spent"] == 600 and not b.inspect("Alice","day1")
rejects(lambda:b.board("day1",4,'[[90,"A"]]'),"DAY_CAPPED")
rejects(lambda:b.board("day1",0,'[[90,"A"]]'),"STALE")
for clock in ["FIXED","ROLLING"]:
    for routes in ["ANY","CHANGE"]:
        for delta in range(1,121):
            day = dict(policy=dict(clock=clock,routes=routes),trips=[],spent=0,anchor=-1,cap=600,fare=250,window=60)
            c.ride(day,0,"A")
            c.ride(day,60,"B")
            c.ride(day,60+delta,"B")
            assert day["spent"] == (250 if clock=="ROLLING" and routes=="ANY" and delta<=60 else 500)
print("TapCeiling passed, including 480 transfer scenarios")
