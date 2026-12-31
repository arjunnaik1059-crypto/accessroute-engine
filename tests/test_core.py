import copy
import random
import unittest
from accessroute import Graph, Policy, ValidationError, route
from accessroute.demo import demo_graph

class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.raw=demo_graph(); self.g=Graph.from_dict(self.raw)

    def test_shortest(self):
        r=route(self.g,'gate','library')
        self.assertEqual(r['edges'],['a','b','c']); self.assertEqual(r['distance_m'],440)

    def test_wheelchair(self):
        r=route(self.g,'gate','library',Policy('wheelchair'))
        self.assertEqual(r['edges'],['a','d','e','f']); self.assertEqual(r['distance_m'],670)
        self.assertEqual(r['blocked'],{'c':'stairs','j':'narrow_path','k':'unknown_accessibility','l':'steep_slope','m':'gravel_surface'})

    def test_closure_reroutes(self):
        r=route(self.g,'gate','library',closed=['c'])
        self.assertEqual(r['status'],'ok'); self.assertNotIn('c',r['edges']); self.assertEqual(r['blocked']['c'],'closed')

    def test_no_route(self):
        r=route(self.g,'gate','library',closed=['a'])
        self.assertEqual(r['status'],'unreachable'); self.assertIsNone(r['cost'])

    def test_same_node(self):
        r=route(self.g,'gate','gate'); self.assertEqual(r['nodes'],['gate']); self.assertEqual(r['cost'],0)

    def test_directed(self):
        self.raw['edges'][0]['bidirectional']=False; g=Graph.from_dict(self.raw)
        self.assertEqual(route(g,'garden','gate')['status'],'unreachable')
        self.assertEqual(route(g,'gate','garden')['status'],'ok')

    def test_unknown_is_opt_in(self):
        self.raw['edges'][9]['width_m']=1.5; g=Graph.from_dict(self.raw)
        self.assertEqual(route(g,'annex','library',Policy('wheelchair'))['blocked']['k'],'unknown_accessibility')
        r=route(g,'annex','library',Policy('wheelchair',allow_unknown=True)); self.assertEqual(r['edges'],['k']); self.assertTrue(r['warnings'])

    def test_constraint_custom(self):
        self.assertEqual(route(self.g,'gate','library',Policy('wheelchair',max_slope_pct=1))['status'],'unreachable')

    def test_validation(self):
        for field,value in [('distance_m',0),('distance_m',float('nan')),('distance_m',True),('width_m',-1),('surface','mud'),('source','missing'),('stairs','false'),('slope_pct',101),('bidirectional',0)]:
            with self.subTest(field=field,value=value):
                raw=copy.deepcopy(self.raw);raw['edges'][0][field]=value
                with self.assertRaises(ValidationError):Graph.from_dict(raw)

    def test_duplicates(self):
        for key in ['nodes','edges']:
            raw=copy.deepcopy(self.raw);raw[key].append(raw[key][0])
            with self.assertRaises(ValidationError):Graph.from_dict(raw)

    def test_query_validation(self):
        for kwargs in [{'closed':['missing']},{'algorithm':'unknown'},{'closed':'a'}]:
            with self.assertRaises(ValidationError):route(self.g,'gate','library',**kwargs)
        with self.assertRaises(ValidationError):route(self.g,'missing','library')
        with self.assertRaises(ValidationError):Policy('wheelchair',allow_unknown='yes')

    def test_immutable(self):
        with self.assertRaises(TypeError): self.g.nodes['new']=self.g.nodes['gate']
        self.raw['nodes'][0]['label']='changed'; self.assertEqual(self.g.nodes['gate'].label,'Main gate')

    def test_low_effort(self):
        r=route(self.g,'gate','library',Policy('low_effort')); self.assertNotIn('c',r['edges']); self.assertGreater(r['cost'],r['distance_m'])

    def test_random_astar_matches_dijkstra(self):
        rng=random.Random(2701)
        for trial in range(60):
            nodes=[dict(id=str(i),x=rng.randint(-100,100),y=rng.randint(-100,100)) for i in range(14)]
            edges=[]
            for i in range(14):
                for j in range(i+1,14):
                    if rng.random()<.26:
                        edges.append(dict(id=f'{i}-{j}',source=str(i),target=str(j),distance_m=rng.randint(1,500),stairs=rng.random()<.15,slope_pct=rng.randint(0,15),width_m=rng.choice([.7,1.4,None]),surface=rng.choice(['smooth','rough','unknown','gravel']),bidirectional=rng.random()<.8))
            g=Graph.from_dict(dict(nodes=nodes,edges=edges))
            for profile in ['walking','wheelchair','low_effort']:
                closed=[e['id'] for e in edges if rng.random()<.12]
                a=route(g,'0','13',Policy(profile),closed=closed)
                d=route(g,'0','13',Policy(profile),closed=closed,algorithm='dijkstra')
                self.assertEqual((a['status'],a['cost']),(d['status'],d['cost']),(trial,profile))

if __name__=='__main__':unittest.main()
