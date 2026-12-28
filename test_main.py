import copy,json,pathlib,subprocess,sys,tempfile,unittest
from main import audit
ROOT=pathlib.Path(__file__).parent
DEMO=json.loads((ROOT/"demo.json").read_text())
def run(d):
    with tempfile.TemporaryDirectory() as folder:
        p=pathlib.Path(folder)/"fixture.json"
        p.write_text(d if isinstance(d,str) else json.dumps(d))
        return subprocess.run([sys.executable,str(ROOT/"main.py"),str(p)],capture_output=True,text=True)
def rows(d):
    return {(r["name"],r["scope"]):r for r in audit(d)["settings"]}
def observation(name,scope,*,present=True,app="fictional-library",release="v3"):
    return {"app":app,"release":release,"name":name,"scope":scope,"present":present}
class Tests(unittest.TestCase):
    def test_demo_cli(self):
        p=run(DEMO);self.assertEqual(p.returncode,1)
        out=json.loads(p.stdout)
        self.assertEqual((out["required_confirmed"],out["required_held"],out["optional_unconfirmed"]),(1,3,1))
    def test_classifications(self):
        r=rows(DEMO)
        self.assertEqual(r["CATALOG_REGION","app"]["classification"],"CONFIRMED")
        self.assertEqual(r["SUMMARY_SERVICE","gateway"]["classification"],"STALE_EVIDENCE")
        self.assertEqual(r["NOTICE_SENDER","gateway"]["classification"],"WRONG_SCOPE")
        self.assertEqual(r["REPORT_FORMAT","app"]["classification"],"MISSING_EVIDENCE")
    def test_ready_with_optional_missing(self):
        x=copy.deepcopy(DEMO)
        x["observations"] += [observation("SUMMARY_SERVICE","gateway"),observation("NOTICE_SENDER","gateway"),observation("REPORT_FORMAT","app")]
        self.assertEqual(run(x).returncode,0)
        self.assertEqual(audit(x)["optional_unconfirmed"],1)
    def test_negative_current_overrides_old_true(self):
        x=copy.deepcopy(DEMO);x["observations"].append(observation("SUMMARY_SERVICE","gateway",present=False))
        self.assertEqual(rows(x)["SUMMARY_SERVICE","gateway"]["classification"],"NOT_SET")
    def test_historical_wrong_scope_not_wrong_current(self):
        x=copy.deepcopy(DEMO);x["observations"][2]["release"]="v2"
        self.assertEqual(rows(x)["NOTICE_SENDER","gateway"]["classification"],"MISSING_EVIDENCE")
    def test_both_scopes_declared(self):
        x=copy.deepcopy(DEMO);x["requirements"].append({"name":"NOTICE_SENDER","scope":"app","required":True})
        self.assertEqual(rows(x)["NOTICE_SENDER","gateway"]["classification"],"MISSING_EVIDENCE")
        self.assertEqual(rows(x)["NOTICE_SENDER","app"]["classification"],"CONFIRMED")
    def test_reorder(self):
        x=copy.deepcopy(DEMO);x["observations"].reverse();x["requirements"].reverse()
        self.assertEqual(audit(x),audit(DEMO))
    def test_duplicate_observation(self):
        x=copy.deepcopy(DEMO);x["observations"]*=2
        self.assertEqual(run(x).returncode,2)
    def test_duplicate_requirement(self):
        x=copy.deepcopy(DEMO);x["requirements"]*=2
        self.assertEqual(run(x).returncode,2)
    def test_secret_value_rejected(self):
        x=copy.deepcopy(DEMO);x["observations"][0]["value"]="synthetic-never-printed"
        p=run(x);self.assertEqual(p.returncode,2);self.assertNotIn("synthetic-never-printed",p.stderr)
    def test_invalid_booleans(self):
        x=copy.deepcopy(DEMO);x["observations"][0]["present"]=1
        self.assertEqual(run(x).returncode,2)
    def test_malformed(self):
        for d in ("{",'{"app":"a","app":"b"}',[],dict(DEMO,requirements=[[]])):
            p=run(d);self.assertEqual(p.returncode,2);self.assertNotIn("Traceback",p.stderr)
if __name__=="__main__":unittest.main()
