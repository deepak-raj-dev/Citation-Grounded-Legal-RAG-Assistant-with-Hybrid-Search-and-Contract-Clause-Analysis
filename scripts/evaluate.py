#!/usr/bin/env python
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
from app.evaluation.ragas_runner import run_evaluation
result=run_evaluation(); print(json.dumps(result, indent=2, default=str)); open('eval_results.json','w').write(json.dumps(result, indent=2, default=str))
