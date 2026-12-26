"""Parallel causal hypotheses with evidence elimination. By Aventure Cloud.

Offline fictional simulation: several root-cause hypotheses are scored in
parallel against topology, timing and behaviour evidence. Contradicting
evidence eliminates; supporting evidence ranks. No live system is contacted.
"""
from dataclasses import dataclass, field

__all__=["Hypothesis","Evidence","Diagnosis","score_hypothesis","search","fictional_incident","evaluate_gate"]

@dataclass(frozen=True)
class Hypothesis:
    name:str
    service:str
    hops_from_symptom:int
    change_minutes_before:int|None=None
    prior:float=0.2

@dataclass(frozen=True)
class Evidence:
    kind:str  # topology | timing | behaviour
    supports:str
    contradicts:str=""
    weight:float=1.0
    note:str=""

@dataclass
class Diagnosis:
    hypothesis:Hypothesis
    score:float
    status:str  # ranked | eliminated
    reasons:list=field(default_factory=list)

def score_hypothesis(h, evidence):
    """Score one hypothesis. Returns a Diagnosis."""
    if h.hops_from_symptom<0: raise ValueError("hops cannot be negative")
    if not 0<=h.prior<=1: raise ValueError("prior must be 0..1")
    score=h.prior*2.0; reasons=[f"prior {h.prior:.2f}"]
    # Topology: closer is more plausible, far causes must earn it with evidence.
    topo=max(0.0,1.0-0.15*h.hops_from_symptom); score+=topo
    reasons.append(f"topology {h.hops_from_symptom} hops (+{topo:.2f})")
    # Timing: a change shortly before the symptom is a strong signal.
    if h.change_minutes_before is not None:
        if h.change_minutes_before<0: raise ValueError("change cannot be after symptom in this model")
        t=1.5 if h.change_minutes_before<=30 else 0.7 if h.change_minutes_before<=180 else 0.1
        score+=t; reasons.append(f"change {h.change_minutes_before} min before (+{t:.2f})")
    eliminated=False
    for e in evidence:
        if e.weight<0: raise ValueError("evidence weight cannot be negative")
        if e.supports==h.name:
            score+=e.weight; reasons.append(f"{e.kind} supports (+{e.weight:.2f}): {e.note}")
        if e.contradicts==h.name:
            score-=2*e.weight; reasons.append(f"{e.kind} contradicts (-{2*e.weight:.2f}): {e.note}")
            if e.weight>=1.0: eliminated=True
    return Diagnosis(h,round(score,3),"eliminated" if eliminated else "ranked",reasons)

def search(hypotheses, evidence):
    """Score all hypotheses in parallel (conceptually) and rank survivors."""
    if not hypotheses: raise ValueError("need at least one hypothesis")
    names=[h.name for h in hypotheses]
    if len(set(names))!=len(names): raise ValueError("hypothesis names must be unique")
    results=[score_hypothesis(h,evidence) for h in hypotheses]
    ranked=sorted([r for r in results if r.status=="ranked"],key=lambda r:-r.score)
    gone=sorted([r for r in results if r.status=="eliminated"],key=lambda r:-r.score)
    return ranked+gone

def fictional_incident():
    """NorthHarvest checkout latency: symptom far from the real cause."""
    hyps=[
        Hypothesis("checkout code regression","checkout-api",0,240,0.3),
        Hypothesis("payment gateway saturation","payments",1,None,0.25),
        Hypothesis("inventory database lock","inventory-db",2,None,0.2),
        Hypothesis("pricing config change","pricing-config",4,12,0.15),
        Hypothesis("network packet loss","network",1,None,0.1),
    ]
    ev=[
        Evidence("behaviour","pricing config change","checkout code regression",1.2,"price lookups retry 5x since config push"),
        Evidence("timing","pricing config change","",1.0,"symptom began 12 min after config change"),
        Evidence("topology","pricing config change","",0.8,"pricing feeds checkout via catalogue, 4 hops"),
        Evidence("behaviour","","payment gateway saturation",1.1,"payment latency flat, error rate normal"),
        Evidence("behaviour","","network packet loss",1.0,"no packet loss on any link"),
        Evidence("behaviour","inventory database lock","",0.4,"some lock waits, but predate symptom by hours"),
    ]
    return hyps,ev

def evaluate_gate():
    hyps,ev=fictional_incident(); out=search(hyps,ev)
    checks={
      "far_cause_wins": out[0].hypothesis.name=="pricing config change",
      "far_cause_is_4_hops": out[0].hypothesis.hops_from_symptom==4,
      "three_eliminated": sum(r.status=="eliminated" for r in out)==3,
      "survivors_ranked_first": all(r.status=="ranked" for r in out[:2]),
      "scores_descending_among_ranked": [r.score for r in out[:2]]==sorted([r.score for r in out[:2]],reverse=True),
    }
    return all(checks.values()),checks
