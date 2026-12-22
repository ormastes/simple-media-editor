"""In-memory transaction oracle for the Beacon test fixture. No media I/O."""
import argparse
import json
import math
from copy import deepcopy
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))
def rows(name):
    return [json.loads(s) for s in (ROOT / name).read_text(encoding="utf-8").splitlines()]
schema = load("request.schema.json")
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)

class Rejected(Exception):
    pass

def require(condition, code):
    if not condition:
        raise Rejected(code)

def change(state, edit):
    key, op = edit["id"], edit["op"]
    require(key not in state["locked"], "Locked")
    if op == "layer.opacity":
        require(key in state["layers"], "UnknownTarget")
        state["layers"][key] = edit["value"]
    elif op == "animation.key":
        require(key in state["curves"], "UnknownTarget")
        require(edit["frame"] < state["duration_frames"], "Range")
        keys = dict(state["curves"][key])
        keys[edit["frame"]] = edit["value"]
        state["curves"][key] = [[t, keys[t]] for t in sorted(keys)]
    elif op == "clip.split":
        clips = state["clips"]
        require(key in clips, "UnknownTarget")
        right, frame = edit["right_id"], edit["frame"]
        require(right not in clips, "DuplicateId")
        start, end = clips[key]["program"]
        src_in, src_out = clips[key]["source"]
        require(start < frame < end, "Range")
        mid = src_in + frame - start
        clips[key] = {"program":[start, frame], "source":[src_in, mid]}
        clips[right] = {"program":[frame, end], "source":[mid, src_out]}
    elif op == "audio.gain":
        require(key in state["gain_db"], "UnknownTarget")
        state["gain_db"][key] = edit["db"]
    else:
        raise Rejected("Schema")

def sample(state, frame):
    require(0 <= frame < state["duration_frames"], "Range")
    keys = state["curves"]["N-beacon"]
    yaw = keys[-1][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if ta <= frame < tb:
            yaw = a + (b - a) * (frame - ta) / (tb - ta)
            break
    return {"frame":frame, "sample_frame":frame*state["fps_den"]*state["sample_rate"]//state["fps_num"],
            "yaw_deg":yaw, "title_opacity":state["layers"]["L-title"],
            "music_gain_db":state["gain_db"]["A-music"],"voice_gain_db":state["gain_db"]["A-voice"],
            "clips":deepcopy(state["clips"])}

class Oracle:
    def __init__(self):
        self.state = load("beacon.json")
        self.plans = {}
        self.undo = []
        self.receipts = {}

    def call(self, request):
        try:
            return self._call(request)
        except Rejected as err:
            return {"ok":False, "error":str(err), "revision":self.state["revision"]}

    def _call(self, q):
        require(validator.is_valid(q), "Schema")
        try:
            body = json.dumps(q,sort_keys=True,allow_nan=False)
        except ValueError:
            raise Rejected("Schema")
        require(q["project"] == self.state["project"], "UnknownProject")
        op, req = q["op"], q["request"]
        if req in self.receipts:
            previous, result = self.receipts[req]
            require(body == previous, "RequestConflict")
            return deepcopy(result)
        rev = self.state["revision"]
        require(q.get("base",q.get("at")) == rev, "StaleRevision")
        out = {"ok":True, "request":req, "revision":rev}
        if op == "media.query":
            out["observed"] = sample(self.state,q["frame"])
        elif op == "media.plan":
            candidate = deepcopy(self.state)
            for i, edit in enumerate(q["edits"]):
                try:
                    change(candidate,edit)
                except Rejected as err:
                    return {"ok":False,"error":str(err),"index":i,"revision":rev}
            handle = "p-" + req
            self.plans[handle] = (rev,candidate)
            out.update(plan=handle,changes=len(q["edits"]))
        elif op in ("media.preview","media.apply"):
            require(q["plan"] in self.plans,"UnknownPlan")
            base, candidate = self.plans[q["plan"]]
            require(base == rev,"StaleRevision")
            if op == "media.preview":
                out.update(quality="state-only", samples=[sample(candidate,f) for f in q["frames"]])
            else:
                commit = "c-" + req
                self.undo.append((commit,self.state))
                self.state = deepcopy(candidate)
                self.state["revision"] = rev + 1
                out.update(commit=commit,revision=rev+1)
        elif op == "media.history":
            require(self.undo and self.undo[-1][0] == q["commit"],"WrongHead")
            _, self.state = self.undo.pop()
            self.state["revision"] = rev + 1
            out.update(undone=q["commit"],revision=rev+1)
        self.receipts[req] = (body,deepcopy(out))
        return out

def exercise():
    client = Oracle()
    initial = deepcopy(client.state)
    requests = rows("requests.jsonl")
    results = []
    for i, q in enumerate(requests):
        result = client.call(q)
        assert result["ok"],(i,result)
        results.append(result)
        if i < 3:
            assert initial == client.state
        if i == 3:
            assert client.call(q) == result
            assert client.state["revision"] == 42 and len(client.undo)==1
            assert client.call(dict(q,plan="other"))["error"]=="RequestConflict"
            assert client.call(dict(q,request="retry"))["error"]=="StaleRevision"
            assert client.call(dict(q,request="retry2",base=42))["error"]=="StaleRevision"
    assert results[1]["changes"]==4
    assert [s["yaw_deg"] for s in results[2]["samples"]]==[0,90,178.75,180,180]
    observed = results[4]["observed"]
    assert observed["yaw_deg"]==90 and observed["sample_frame"]==144000
    assert observed["clips"]=={"V1-cam":{"program":[0,144],"source":[0,144]},
                               "V1-cam-b":{"program":[144,288],"source":[144,288]}}
    assert observed["voice_gain_db"]==0 and observed["title_opacity"]==0.75
    assert math.isclose(10**(observed["music_gain_db"]/20),0.5011872336272722)
    assert results[6]["observed"]==results[0]["observed"]
    assert client.state==dict(initial,revision=43)
    assert client.call(requests[3])==results[3] and client.state==dict(initial,revision=43)
    for case in rows("rejections.jsonl"):
        test = Oracle()
        bad = test.call(case["request"])
        assert not bad["ok"] and bad["error"]==case["expected_error"], (case,bad)
        assert test.state == initial and not test.undo and not test.plans
    return results

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without optimization so checks remain enabled")
    parser=argparse.ArgumentParser()
    parser.add_argument("--replay",action="store_true",help="print the expected JSONL for the bundled scenario")
    args=parser.parse_args()
    result=exercise()
    if args.replay:
        for reply in result:
            print(json.dumps(reply,separators=(",",":")))
    else:
        assert result == rows("expected.jsonl")
        print("PASS   7 workflow steps, 15 refusal cases, stale-plan checks, duplicate and undo replay")

