import json,sys,unittest
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from lab import make_event,analysis_query
class TestLab(unittest.TestCase):
 def test_event_schema_matches_mapping(self):
  mapping=json.loads((Path(__file__).resolve().parents[1]/'config/index.json').read_text())
  self.assertEqual(set(make_event(1,datetime.now(timezone.utc))),set(mapping['mappings']['properties']))
 def test_query_has_time_and_failure_filters(self):
  q=analysis_query('2026-01-01T00:00:00+00:00')
  self.assertIn('@timestamp',q['query']['range']);self.assertIn('timeout',q['aggs']['by_node']['aggs']['failures']['filter']['terms']['status'])
