import json, sys
from . import compare
from .core import unique

if __name__=="__main__":
    try:
        if len(sys.argv)!=2:
            raise ValueError("usage: python -m janus request.json")
        with open(sys.argv[1],encoding="utf-8") as f:
            print(json.dumps(compare(json.load(f,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(json.dumps(dict(error=str(e),effects=[])))
        sys.exit(2)
