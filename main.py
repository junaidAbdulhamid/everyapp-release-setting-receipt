"""Check synthetic release configuration metadata, not setting values."""
import json
import sys

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def token(v):
    return isinstance(v,str) and bool(v.strip()) and v.strip()==v

def shape(v,keys):
    return isinstance(v,dict) and set(v)==set(keys)

def unique_object(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,"duplicate JSON key")
        result[k]=v
    return result

def audit(data):
    require(shape(data,["app","target_release","requirements","observations"]),"invalid schema")
    app,target=data["app"],data["target_release"]
    require(token(app) and token(target),"invalid app or release")
    require(isinstance(data["requirements"],list) and data["requirements"],"no requirements")
    wanted={}
    for r in data["requirements"]:
        require(shape(r,["name","scope","required"]),"invalid requirement")
        require(token(r["name"]) and r["scope"] in ("gateway","app") and type(r["required"]) is bool,"invalid requirement values")
        key=(r["name"],r["scope"])
        require(key not in wanted,"duplicate requirement")
        wanted[key]=r
    records={}
    require(isinstance(data["observations"],list),"observations must be an array")
    for obs in data["observations"]:
        require(shape(obs,["app","release","name","scope","present"]),"invalid observation")
        require(all(token(obs[k]) for k in ("app","release","name")) and obs["scope"] in ("gateway","app") and type(obs["present"]) is bool,"invalid observation values")
        key=(obs["app"],obs["release"],obs["name"],obs["scope"])
        require(key not in records,"duplicate observation")
        records[key]=obs["present"]
    rows=[]
    for (name,scope), r in sorted(wanted.items()):
        exact=(app,target,name,scope)
        historical=sorted(release for a,release,n,s in records if a==app and n==name and s==scope and release!=target)
        other_scope="app" if scope=="gateway" else "gateway"
        wrong=(app,target,name,other_scope)
        # If both scopes are intentionally required, a matching name in
        # the other scope is not evidence of misplacement.
        wrong_scope_present=(name,other_scope) not in wanted and records.get(wrong) is True
        if exact in records:
            classification="CONFIRMED" if records[exact] else "NOT_SET"
        elif wrong_scope_present:
            classification="WRONG_SCOPE"
        elif historical:
            classification="STALE_EVIDENCE"
        else:
            classification="MISSING_EVIDENCE"
        status="READY" if classification=="CONFIRMED" else "HOLD" if r["required"] else "OPTIONAL_NOT_CONFIRMED"
        rows.append({"name":name,"scope":scope,"required":r["required"],"classification":classification,
                     "wrong_scope_present":wrong_scope_present,"historical_releases":historical,"status":status})
    unrelated=sum(a!=app or (n,s) not in wanted for a,release,n,s in records)
    required_confirmed=sum(r["required"] and r["status"]=="READY" for r in rows)
    required_held=sum(r["status"]=="HOLD" for r in rows)
    optional_unconfirmed=sum(r["status"]=="OPTIONAL_NOT_CONFIRMED" for r in rows)
    return {"status":"HOLD" if required_held else "READY","app":app,"target_release":target,
            "required_confirmed":required_confirmed,"required_held":required_held,
            "optional_unconfirmed":optional_unconfirmed,"nonmatching_observation_count":unrelated,"settings":rows}

def main():
    if len(sys.argv)!=2:
        print("Usage: python main.py fixture.json",file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1],encoding="utf-8") as f:
            out=audit(json.load(f,object_pairs_hook=unique_object))
    except (ValueError,OSError,RecursionError) as exc:
        print(f"Invalid input: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(out,indent=2))
    return 0 if out["status"]=="READY" else 1

if __name__=="__main__":
    sys.exit(main())
