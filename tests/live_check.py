"""Run explicitly against the local lab after `python src/lab.py --count 200`."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from lab import INDEX, request

mapping = request('GET', f'/{INDEX}/_mapping')[INDEX]['mappings']
assert mapping['dynamic'] == 'strict'
result = request('POST', f'/{INDEX}/_count', {'query': {'bool': {'filter': [
    {'term': {'status': 'timeout'}}, {'range': {'@timestamp': {'gte': 'now-1d'}}}
]}}})
assert result['count'] == 42, result
print('Live mapping and time-filtered timeout count verified.')
