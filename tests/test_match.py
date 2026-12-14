from app import compatibility, Profile
import pytest

def test_match():
    a={"city":"Chennai","budget":20000,"sleep":"early","cleanliness":"tidy"}
    assert compatibility(a,a)==100
    assert compatibility(a,{**a,"city":"Bengaluru"})==0
    assert compatibility(a,{**a,"sleep":"late"})==70
    assert compatibility(a,{**a,"sleep":"flexible"})==100

def test_profile_validation():
    with pytest.raises(ValueError): Profile(city="Chennai",budget=0,sleep="early",cleanliness="tidy")
