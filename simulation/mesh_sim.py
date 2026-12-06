"""Small deterministic store/forward simulation for the academic demo."""
import networkx as nx
from dataclasses import dataclass, field
from heapq import heappush, heappop
@dataclass(order=True)
class Packet:
    sort_key: tuple
    message_id: str=field(compare=False)
    priority: str=field(compare=False)
    path: list=field(compare=False,default_factory=list)

def run_demo():
    graph=nx.Graph();graph.add_edges_from([('Sender','Relay-A'),('Relay-A','Relay-B'),('Relay-B','Gateway')])
    queue=[];rank={'CRITICAL':0,'URGENT':1,'ROUTINE':2}
    for mid,p in [('RQ-101','ROUTINE'),('RQ-102','CRITICAL'),('RQ-103','URGENT')]:heappush(queue,Packet((rank[p],0),mid,p))
    out=[]
    while queue:
        packet=heappop(queue);packet.path=nx.shortest_path(graph,'Sender','Gateway');out.append({'id':packet.message_id,'priority':packet.priority,'path':packet.path,'hops':len(packet.path)-1})
    return out
if __name__=='__main__':
    for item in run_demo():print(item)
