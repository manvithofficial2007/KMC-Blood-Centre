"""Integration verification for KMC Hospital blood bank clone."""
import sys
sys.path.insert(0, '.')

from app import create_app
from config import Config

app = create_app()
client = app.test_client()

API_SECRET = Config.LIFELINK_API_SECRET
HEADERS = {'Authorization': 'Bearer ' + API_SECRET, 'Content-Type': 'application/json'}

results = []

def check(name, condition, detail=''):
    status = 'PASS' if condition else 'FAIL'
    results.append((name, status))
    icon = '[OK]' if condition else '[FAIL]'
    print(f'  {icon} {name}' + (f': {detail}' if detail else ''))
    if not condition:
        raise AssertionError(f'FAILED: {name}')

print('=' * 60)
print('TEST 1: Blood bank identity verification')
print('=' * 60)
r = client.get('/api/v1/blood-bank/profile')
bb = r.get_json().get('blood_bank', {})
print('  blood_bank_id  :', bb.get('blood_bank_id'))
print('  blood_bank_name:', bb.get('blood_bank_name'))
print('  hospital_name  :', bb.get('hospital_name'))
print('  city           :', bb.get('city'))
print('  latitude       :', bb.get('latitude'))
print('  longitude      :', bb.get('longitude'))
check('blood_bank_id is kmc-hospital-mangalore-001', bb.get('blood_bank_id') == 'kmc-hospital-mangalore-001')
check('hospital_name is KMC Hospital Mangalore', 'KMC Hospital' in str(bb.get('hospital_name', '')))
check('city is Mangalore', bb.get('city') == 'Mangalore')
check('latitude set', bb.get('latitude') is not None)
check('longitude set', bb.get('longitude') is not None)

print()
print('=' * 60)
print('TEST 2: blood_bank_id in availability response')
print('=' * 60)
r = client.get('/api/v1/inventory/availability?blood_group=O%2B')
data = r.get_json()
check('blood_bank_id in availability', data['blood_bank']['blood_bank_id'] == 'kmc-hospital-mangalore-001',
      data['blood_bank']['blood_bank_id'])

print()
print('=' * 60)
print('TEST 3: Receive blood request from BloodBridge')
print('=' * 60)
req_body = {
    'request_id': 'BB-REQ-VERIFY-001',
    'blood_group': 'O+',
    'component_type': 'Whole Blood',
    'units_requested': 2,
    'hospital_name': 'KMC Hospital, Mangalore',
    'patient_name': 'Test Patient',
    'contact_phone': '+91-9876543210',
    'urgency': 'Urgent',
}
r = client.post('/api/v1/requests', headers=HEADERS, json=req_body)
data = r.get_json()
print('  POST /api/v1/requests status:', r.status_code)
print('  request_id    :', data.get('request_id'))
print('  blood_bank_id :', data.get('blood_bank_id'))
check('receive_request returns 201', r.status_code == 201)
check('blood_bank_id in receive response', data.get('blood_bank_id') == 'kmc-hospital-mangalore-001')

print()
print('=' * 60)
print('TEST 4: Accept the request (status sync)')
print('=' * 60)
r = client.patch('/api/v1/requests/BB-REQ-VERIFY-001/status', headers=HEADERS, json={'status': 'Accepted'})
data = r.get_json()
print('  PATCH status:', r.status_code, '| request status:', data.get('status'), '| blood_bank_id:', data.get('blood_bank_id'))
check('accept status 200', r.status_code == 200)
check('status set to Accepted', data.get('status') == 'Accepted')
check('blood_bank_id in accept response', data.get('blood_bank_id') == 'kmc-hospital-mangalore-001')

print()
print('=' * 60)
print('TEST 5: Reject with Cancelled status')
print('=' * 60)
r = client.patch('/api/v1/requests/BB-REQ-VERIFY-001/status', headers=HEADERS, json={'status': 'Cancelled'})
data = r.get_json()
print('  PATCH cancel status:', r.status_code, '| new status:', data.get('status'))
check('cancel status 200', r.status_code == 200)
check('status set to Cancelled', data.get('status') == 'Cancelled')

print()
print('=' * 60)
print('TEST 6: List requests includes blood_bank_id')
print('=' * 60)
r = client.get('/api/v1/requests', headers=HEADERS)
data = r.get_json()
print('  blood_bank_id:', data.get('blood_bank_id'))
print('  total requests:', len(data.get('requests', [])))
found = [x for x in data.get('requests', []) if x['request_id'] == 'BB-REQ-VERIFY-001']
print('  BB-REQ-VERIFY-001 status:', found[0]['status'] if found else 'NOT FOUND')
check('list requests blood_bank_id', data.get('blood_bank_id') == 'kmc-hospital-mangalore-001')
check('request found in list', len(found) == 1)

print()
print('=' * 60)
print('TEST 7: Unauthenticated access to request endpoints rejected')
print('=' * 60)
r = client.post('/api/v1/requests', json=req_body)
check('POST /requests without token = 401', r.status_code == 401)
r = client.get('/api/v1/requests')
check('GET /requests without token = 401', r.status_code == 401)

print()
print('=' * 60)
print('TEST 8: Inventory API returns this banks blood_bank_id')
print('=' * 60)
r = client.get('/api/v1/inventory')
data = r.get_json()
check('inventory response blood_bank_id', data['blood_bank']['blood_bank_id'] == 'kmc-hospital-mangalore-001',
      data['blood_bank']['blood_bank_id'])
print('  inventory count:', len(data.get('inventory', [])), '(empty = independent DB)')

print()
print('=' * 60)
print('ALL', len(results), 'TESTS PASSED')
print('=' * 60)
