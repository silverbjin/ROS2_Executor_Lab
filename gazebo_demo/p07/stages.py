"""D03-D10 stage dispatcher. No hardware use."""
import argparse,json,sys,traceback
from pathlib import Path
import rclpy
from .common import Trace
from .d03_d04 import d03,d04
from .d05 import d05
from .d06_d07 import d67
from .d08 import d08
from .d09 import d09
from .d10 import d10

STAGES={
    "d03":d03,"d04":d04,
    "d05-direct":lambda t:d05(t,"direct"),"d05-worker":lambda t:d05(t,"worker"),
    "d06-single":lambda t:d67(t,"single",.5),"d06-short":lambda t:d67(t,"short",0.),
    "d07-default":lambda t:d67(t,"default",.5),"d07-split":lambda t:d67(t,"split",.5),
    "d07-reentrant":lambda t:d67(t,"reentrant",.5),
    "d08-race":lambda t:d08(t,False),"d08-lock":lambda t:d08(t,True),
    "d09-blocking":lambda t:d09(t,"blocking"),"d09-async":lambda t:d09(t,"async"),"d09-external":lambda t:d09(t,"external"),
    "d10":d10,
}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage",choices=STAGES);p.add_argument("out",type=Path)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    t=Trace(a.out/"events.jsonl");result={"stage":a.stage}
    rclpy.init()
    try:
        result.update(STAGES[a.stage](t));result["pass"]=True
    except Exception as e:
        result["pass"]=False;result["error"]=repr(e);traceback.print_exc()
    finally:
        if rclpy.ok():rclpy.shutdown()
        t.close()
        (a.out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(result),flush=True)
    return int(not result["pass"])
if __name__=="__main__":sys.exit(main())
