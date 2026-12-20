"""Opaque authenticated keyset cursor, scoped to a single synthetic account."""
import base64, hashlib, hmac, json, os
from datetime import datetime
from uuid import UUID
from fastapi import HTTPException

def secret():
    s=os.getenv("CURSOR_SIGNING_KEY","")
    if len(s)<32:
        raise HTTPException(503,"cursor signing key not configured")
    return s.encode()

def encode_cursor(account_id:int, stamp:datetime, transfer_id:UUID)->str:
    raw=json.dumps({"a":account_id,"t":stamp.isoformat(),"id":str(transfer_id)},separators=(',',':')).encode()
    sig=hmac.new(secret(),raw,hashlib.sha256).digest()
    return base64.urlsafe_b64encode(raw+sig).decode().rstrip('=')

def decode_cursor(cursor:str, account_id:int):
    try:
        if len(cursor)>512:
            raise ValueError()
        buf=base64.urlsafe_b64decode(cursor+'='*((-len(cursor))%4))
        raw,sig=buf[:-32],buf[-32:]
        if len(sig)!=32 or not hmac.compare_digest(sig,hmac.new(secret(),raw,hashlib.sha256).digest()):
            raise ValueError()
        obj=json.loads(raw)
        if set(obj)!={'a','t','id'} or type(obj['a']) is not int or obj['a']!=account_id:
            raise ValueError()
        dt=datetime.fromisoformat(obj['t'])
        if dt.tzinfo is None: raise ValueError()
        return (dt,UUID(obj['id']))
    except (ValueError,TypeError,KeyError,UnicodeError,OverflowError):
        raise HTTPException(422,"invalid cursor") from None
