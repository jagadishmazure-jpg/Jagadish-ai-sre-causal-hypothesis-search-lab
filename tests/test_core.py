import pytest
from causal_hypothesis_search.core import *
def test_far_cause_wins():
    h,e=fictional_incident(); assert search(h,e)[0].hypothesis.name=="pricing config change"
def test_eliminated_count():
    h,e=fictional_incident(); assert sum(r.status=="eliminated" for r in search(h,e))==3
def test_ranked_before_eliminated():
    h,e=fictional_incident(); s=[r.status for r in search(h,e)]; assert s.index("eliminated")>s.index("ranked")
def test_empty_raises():
    with pytest.raises(ValueError): search([],[])
def test_duplicate_names_raise():
    with pytest.raises(ValueError): search([Hypothesis("a","s",0),Hypothesis("a","t",1)],[])
def test_negative_hops_raise():
    with pytest.raises(ValueError): score_hypothesis(Hypothesis("a","s",-1),[])
def test_bad_prior_raises():
    with pytest.raises(ValueError): score_hypothesis(Hypothesis("a","s",0,None,2),[])
def test_future_change_raises():
    with pytest.raises(ValueError): score_hypothesis(Hypothesis("a","s",0,-5),[])
def test_negative_weight_raises():
    with pytest.raises(ValueError): score_hypothesis(Hypothesis("a","s",0),[Evidence("timing","a","",-1)])
def test_support_raises_score():
    a=score_hypothesis(Hypothesis("a","s",1),[]).score
    b=score_hypothesis(Hypothesis("a","s",1),[Evidence("timing","a","",1.0)]).score
    assert b>a
def test_strong_contradiction_eliminates():
    assert score_hypothesis(Hypothesis("a","s",0),[Evidence("behaviour","","a",1.0)]).status=="eliminated"
def test_weak_contradiction_only_penalises():
    r=score_hypothesis(Hypothesis("a","s",0),[Evidence("behaviour","","a",0.4)]); assert r.status=="ranked"
def test_recent_change_beats_old_change():
    recent=score_hypothesis(Hypothesis("a","s",2,10),[]).score
    old=score_hypothesis(Hypothesis("a","s",2,600),[]).score
    assert recent>old
def test_closer_topology_scores_higher_all_else_equal():
    assert score_hypothesis(Hypothesis("a","s",0),[]).score>score_hypothesis(Hypothesis("a","s",5),[]).score
def test_far_cause_can_overcome_distance_with_evidence():
    near=Hypothesis("near","s",0,None,0.2); far=Hypothesis("far","t",5,5,0.2)
    ev=[Evidence("timing","far","",1.0),Evidence("behaviour","far","",1.0)]
    assert search([near,far],ev)[0].hypothesis.name=="far"
def test_reasons_recorded():
    h,e=fictional_incident(); assert len(search(h,e)[0].reasons)>=4
def test_gate_passes():
    ok,checks=evaluate_gate(); assert ok and all(checks.values())
def test_deterministic():
    h,e=fictional_incident(); assert [r.hypothesis.name for r in search(h,e)]==[r.hypothesis.name for r in search(h,e)]
def test_single_hypothesis():
    assert search([Hypothesis("only","s",0)],[])[0].status=="ranked"
def test_irrelevant_evidence_ignored():
    a=score_hypothesis(Hypothesis("a","s",1),[]).score
    b=score_hypothesis(Hypothesis("a","s",1),[Evidence("timing","other","",1.0)]).score
    assert a==b
