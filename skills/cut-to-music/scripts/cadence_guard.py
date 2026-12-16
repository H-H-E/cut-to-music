"""Protect visible performance and keep the hit. Run with Python 3.10+.

Feed the final time map for EACH visible source layer. Use presentation
seconds when the source has variable or mixed frame rates. A hold in one
frame rate converted to another can be normal. Validate the continuous
map before rounding source positions to actual frames.
"""
from dataclasses import dataclass
from math import isfinite
from statistics import mean


@dataclass(frozen=True)
class Assessment:
    approved: bool
    peak: float
    signed_mean: float
    reason: str

def review(source_seconds, output_fps, *, motion="unknown", exception=""):
    """Evaluate adjacent retime steps. Any human or unknown defaults to locked."""
    if len(source_seconds) < 2 or output_fps <= 0 or not isfinite(output_fps):
        raise ValueError("Provide two or more samples and a positive frame rate")
    steps = [(q-p)*output_fps for p,q in zip(source_seconds,source_seconds[1:])]
    if not all(isfinite(v) for v in steps):
        raise ValueError("Invalid source time")
    peak = max(abs(v) for v in steps)
    natural = all(abs(v-1) < 1e-5 for v in steps)
    opted_in = motion == "nonhuman" and bool(exception.strip())
    reason = ("1x forward" if natural else "reviewed exception / " + exception
              if opted_in else "move the in-point, cut away or replace")
    return Assessment(natural or opted_in, peak, mean(steps), reason)

def place_contact(source_frame, output_hit, shot_in, shot_out, legal_in, legal_out):
    """All arguments use the same conformed frame rate. Out frames are exclusive."""
    if not shot_in <= output_hit < shot_out:
        raise ValueError("Target is outside the shot")
    start = source_frame - (output_hit - shot_in)
    stop = start + (shot_out - shot_in)
    if start < legal_in or stop > legal_out:
        return {"ok":False, "trim_head":max(0,legal_in-start),
                "trim_tail":max(0,stop-legal_out),
                "action":"Use a cutaway or change the shot boundary."}
    return {"ok":True, "source_in":start, "source_out":stop}

def tests():
    assert review([n/24 for n in range(19)],24,motion="walk").approved
    assert not review([0,.5/24,2/24,3/24],24,motion="walk").approved
    assert not review([0,2/24],24).approved
    assert not review([0,-1/24],24,motion="talk",exception="wind").approved
    assert not review([0,0],24,motion="run").approved
    assert not review([0,3/24],24,motion="nonhuman").approved
    assert review([0,2/24],24,motion="nonhuman",exception="dust").approved
    assert place_contact(245,110,100,120,230,260)["source_in"]==235
    assert place_contact(245,110,100,120,237,260)["trim_head"]==2
    assert place_contact(245,110,100,120,230,251)["trim_tail"]==4
    print("10 timing and placement tests passed")

if __name__=="__main__":
    tests()
