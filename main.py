"""Compare locally exported JSON responses against per-role field contracts."""
def paths(node,prefix=""):
    if isinstance(node,dict):
        if not node and prefix:
            yield prefix
        for key,value in node.items():
            name=f"{prefix}.{key}" if prefix else key
            if "." in key or "[" in key or "]" in key:
                raise ValueError("Unexpected delimiters in an exported field name")
            yield from paths(value,name)
    elif isinstance(node,list):
        if not node and prefix:
            yield prefix
        for value in node:
            yield from paths(value,prefix+"[]")
    elif prefix:
        yield prefix

def required_exists(node,segments):
    if not segments:
        return True
    key,*suffix=segments
    if not isinstance(node,dict):
        return False
    if key.endswith("[]"):
        values=node.get(key[:-2])
        return isinstance(values,list) and all(required_exists(item,suffix) for item in values)
    return key in node and required_exists(node[key],suffix)

def evaluate(data):
    contracts=data["contracts"]
    findings=[]
    for sample in data["exports"]:
        contract=contracts.get(sample["role"])
        if contract is None:
            findings.append({"name":sample["name"],"status":"unknown_role","unexpected":[],"missing":[]})
            continue
        observed=set(paths(sample["json"]))
        allowed=contract["allow"]
        extras=sorted(key for key in observed if key not in allowed and not any(
            field.startswith(key+".") or field.startswith(key+"[]") for field in allowed))
        missing=sorted(key for key in set(contract["require"])
                       if not required_exists(sample["json"],key.split(".")))
        findings.append({"name":sample["name"],"status":"review" if extras or missing else "pass",
                         "unexpected":extras,"missing":missing})
    return findings

if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample",nargs="?",type=Path,default=Path(__file__).with_name("样例数据.json"))
    data=json.loads(parser.parse_args().sample.read_text(encoding="utf-8"))
    print(json.dumps(evaluate(data),ensure_ascii=False,indent=2))
