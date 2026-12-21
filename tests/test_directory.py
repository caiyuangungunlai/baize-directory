import sys; import os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from baize_directory import niche_score, estimate, build, SAMPLE
import tempfile, pathlib
def test_score(): assert niche_score(8,4,8,7,5)[0]>=70
def test_est(): assert estimate(10000,.05,.02,20)['total_hypothesis']==200
def test_build():
 with tempfile.TemporaryDirectory() as d:
  build(SAMPLE,d); assert pathlib.Path(d,'index.html').exists(); assert 'Sponsored' in pathlib.Path(d,'index.html').read_text()
if __name__=='__main__': test_score();test_est();test_build();print('ok')
