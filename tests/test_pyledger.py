import json
import subprocess
import sys
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch
import pytest
import main
from models.transaction import Transaction
from services.ledger import Ledger

D = Decimal

def make_transaction():
    return Transaction(1, 'Lunch', D('100.50'), 'expense', 'Food', '2026-12-10')

@pytest.mark.parametrize('field,value,expected', [
    ('description',' Lunch ','Lunch'), ('category',' Food ','Food'),
    ('amount',D('0.01'),D('0.01')), ('amount',D('100'),D('100')),
    ('transaction_type',' INCOME ','income'), ('transaction_type','expense','expense'),
    ('date','2024-02-29','2024-02-29'), ('date',' 2026-12-10 ','2026-12-10')])
def test_valid_setters(field,value,expected):
    t=make_transaction(); setattr(t,field,value); assert getattr(t,field)==expected

@pytest.mark.parametrize('field,value,error', [
    ('description',' ',ValueError),('description',1,TypeError),('category','',ValueError),('category',None,TypeError),
    ('amount',D('0'),ValueError),('amount',D('-1'),ValueError),('amount',D('1.001'),ValueError),
    ('amount',D('NaN'),ValueError),('amount',D('Infinity'),ValueError),('amount',D('-Infinity'),ValueError),('amount',D('sNaN'),ValueError),('amount',1.5,TypeError),
    ('transaction_type','transfer',ValueError),('transaction_type',None,TypeError),
    ('date','2025-02-29',ValueError),('date','2026-04-31',ValueError),('date','2026-2-01',ValueError),('date','20261210',ValueError),('date',123,TypeError)])
def test_invalid_setters(field,value,error):
    t=make_transaction(); old=getattr(t,field)
    with pytest.raises(error): setattr(t,field,value)
    assert getattr(t,field)==old

def test_constructor_validation():
    with pytest.raises(ValueError): Transaction(1,'',D('1'),'income','Pay','2026-12-10')

def test_serialization():
    t=make_transaction(); assert t.to_dict()=={'id':1,'description':'Lunch','amount':'100.50','type':'expense','category':'Food','date':'2026-12-10'}
    assert 'JMD 100.50' in str(t)

def test_ledger_crud():
    l=Ledger([],1); assert not l.has_transactions(); t=l.add_transaction('Lunch',D('1'),'expense','Food','2026-12-10'); assert l.has_transactions(); assert t.transaction_id==1 and l.next_id==2; assert l.search_transactions(1) is t; assert l.search_transactions(99) is None
    assert l.delete_transaction(1); assert not l.has_transactions(); assert not l.delete_transaction(1)
    assert l.add_transaction('Pay',D('2'),'income','Job','2026-12-10').transaction_id==2

@pytest.mark.parametrize('field,value,attr',[('description','New','description'),('amount',D('3.50'),'amount'),('type','income','transaction_type'),('category','Other','category'),('date','2026-12-11','date')])
def test_edit(field,value,attr):
    t=make_transaction(); l=Ledger([t],2); assert l.edit_transaction(1,field,value); assert getattr(t,attr)==value

def test_ledger_rejections():
    t=make_transaction(); l=Ledger([t],2); assert not l.edit_transaction(99,'amount',D('1')); assert not l.edit_transaction(1,'id',2)
    with pytest.raises(ValueError): l.edit_transaction(1,'amount',D('-1'))
    with pytest.raises(ValueError): l.add_transaction('',D('1'),'expense','Food','2026-12-10')
    assert l.next_id==2 and len(l.get_transactions())==1 and t.amount==D('100.50')

def test_copy():
    l=Ledger([make_transaction()],2); l.get_transactions().clear(); assert l.has_transactions()

@pytest.mark.parametrize('function,inputs,expected',[(main.get_description,['','  ',' Lunch '],'Lunch'),(main.get_category,['',' Food '],'Food'),(main.get_amount,['abc','0','-1','1.234','NaN','Infinity','12.50'],D('12.50')),(main.get_type,['transfer',' INCOME '],'income'),(main.get_date,['2026-2-1','2025-02-29','2024-02-29'],'2024-02-29'),(main.field_to_edit,['id',' AMOUNT '],'amount')])
def test_input_retry(function,inputs,expected):
    with patch('builtins.input',side_effect=inputs): assert function()==expected

def test_id_input():
    with patch('builtins.input',side_effect=['abc','-1','99','1']): assert main.get_transaction_id('3',[make_transaction()])==1
    with patch('builtins.input',return_value='0'): assert main.get_transaction_id('4',[make_transaction()]) is None

def test_missing_file(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path); assert main.load_transactions()=={'next_id':1,'transactions':[]}

def test_roundtrip(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path); t=make_transaction(); main.save_transactions([t],2); data=main.load_transactions(); assert data['next_id']==2 and data['transactions'][0].to_dict()==t.to_dict(); assert not Path('transactions.tmp').exists()

@pytest.mark.parametrize('case',['root','missing_key','next_id_zero','next_id_bool','list','entry','duplicate','id_zero','id_bool','id_too_high','amount_number','amount_invalid','amount_negative','amount_nan','amount_precision','description_blank','category_blank','type_invalid','date_invalid','missing_field','malformed_json','invalid_utf8'])
def test_corrupt_saved_data(case,tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path); t=make_transaction().to_dict(); data={'next_id':2,'transactions':[t]}
    match case:
        case 'root': data=[]
        case 'missing_key': del data['next_id']
        case 'next_id_zero': data['next_id']=0
        case 'next_id_bool': data['next_id']=True
        case 'list': data['transactions']={}
        case 'entry': data['transactions']=[None]
        case 'duplicate': data['transactions'].append(t.copy())
        case 'id_zero': t['id']=0
        case 'id_bool': t['id']=True
        case 'id_too_high': t['id']=2
        case 'amount_number': t['amount']=10
        case 'amount_invalid': t['amount']='abc'
        case 'amount_negative': t['amount']='-1'
        case 'amount_nan': t['amount']='NaN'
        case 'amount_precision': t['amount']='1.001'
        case 'description_blank': t['description']=' '
        case 'category_blank': t['category']=''
        case 'type_invalid': t['type']='transfer'
        case 'date_invalid': t['date']='2026-02-30'
        case 'missing_field': del t['date']
    raw=b'{' if case=='malformed_json' else b'\xff' if case=='invalid_utf8' else json.dumps(data).encode(); p=Path('transactions.json'); p.write_bytes(raw)
    with pytest.raises(SystemExit) as e: main.load_transactions()
    assert 'Original file preserved' in str(e.value); assert p.read_bytes()==raw

def test_save_failure(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path); main.save_transactions([make_transaction()],2); p=Path('transactions.json'); before=p.read_bytes()
    with patch('main.os.replace',side_effect=OSError('simulated')):
        with pytest.raises(SystemExit): main.save_transactions([],2)
    assert p.read_bytes()==before

def cli(tmp_path,lines):
    result=subprocess.run([sys.executable,str(Path(main.__file__).resolve())],input='\n'.join(lines)+'\n',text=True,capture_output=True,cwd=tmp_path,timeout=5)
    assert result.returncode==0,result.stderr
    return result.stdout

def test_cli_lifecycle(tmp_path):
    out=cli(tmp_path,['2','','9','','1',' ','Lunch','bad','100.50','bad','expense','Food','2026-02-30','2026-12-10','','1','Salary','5000','income','Work','2026-12-10','','2','','3','99','1','','4','1','amount','-2','120.75','','4','1','description','Dinner','','4','1','category','Dining','','4','1','type','income','','4','1','date','2026-12-11','','5','2','','5','0','','0'])
    for s in ['No transactions available','Invalid option','successfully added','total number of transactions is 2','Transaction #99 was not found','successfully updated','has been removed','Operation cancelled','Thanks for using PyLedger']: assert s in out
    p=tmp_path/'transactions.json'; data=json.loads(p.read_text()); assert data=={'next_id':3,'transactions':[{'id':1,'description':'Dinner','amount':'120.75','type':'income','category':'Dining','date':'2026-12-11'}]}
    out=cli(tmp_path,['2','','1','Bus','20','expense','Travel','2026-12-11','','0']); assert 'Dinner' in out and 'Transaction #3 successfully added' in out
    assert json.loads(p.read_text())['next_id']==4

def test_cli_empty_operations(tmp_path):
    out=cli(tmp_path,['2','','3','','4','','5','','0']); assert out.count('No transactions available.')==4
