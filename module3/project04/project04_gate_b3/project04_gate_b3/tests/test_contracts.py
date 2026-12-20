import pytest
from pydantic import ValidationError
from contracts.models import AccountInput,HistoryInput,AccountOutput

def test_account_strict():
    assert AccountInput(account_id=1001).account_id==1001
    for bad in ["1001",True,0,-1]:
        with pytest.raises(ValidationError):AccountInput(account_id=bad)

def test_history_bounds():
    for n in [0,51,True]:
        with pytest.raises(ValidationError):HistoryInput(account_id=1001,limit=n)

def test_extra_fields_rejected():
    with pytest.raises(ValidationError):AccountInput.model_validate({'account_id':1001,'sql':'DELETE FROM accounts'})

def test_amount_contract():
    AccountOutput(account_id=1,display_name='Synthetic',currency='USD',balance='10.00')
    with pytest.raises(ValidationError):AccountOutput(account_id=1,display_name='Synthetic',currency='USD',balance='10.001')
