"""Optional integration smoke test: python tests/dashboard_smoke.py from project root."""
from streamlit.testing.v1 import AppTest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
a=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=25).run()
assert not a.exception and not a.error
print("Overview OK")
for p in ["Workflow scheduler","Batch scheduling","Revenue optimizer","CPU monitoring","Benchmarks"]:
    a.sidebar.radio[0].set_value(p).run()
    assert not a.exception and not a.error,(p,[e.message for e in a.exception])
    print(p,"OK")
a.sidebar.radio[0].set_value("Workflow scheduler").run()
a.checkbox[0].check().run()
assert "cycle" in a.error[0].value.lower()
print("Cycle error correctly displayed")
a.checkbox[0].uncheck().run()
a.radio(key="dag_tasks.csv").set_value("Générer").run()
assert not a.exception and not a.error
print("Generated workflow OK")
