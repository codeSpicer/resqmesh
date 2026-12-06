import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.classifier import classify

def test_critical(): assert classify('Two people are trapped in a building')['priority']=='CRITICAL'
def test_urgent(): assert classify('There is flooding in the street')['priority']=='URGENT'
def test_routine(): assert classify('Please check the area when possible')['priority']=='ROUTINE'
