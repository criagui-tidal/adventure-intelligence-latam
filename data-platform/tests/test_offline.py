import unittest
import json
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import HTTPServer
from test_osm import fixture, TIME, transform
from adventure_data.planner import plan
from adventure_data.server import service

class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.data = transform(fixture(),TIME,True)
        self.req = dict(message="4 días Medellin Mirador Campamento Posada Valle 50% gasolina 200 km",
                        motorcycle="Himalayan 450")

    def test_multiday(self):
        route = plan(self.data,self.req)
        self.assertEqual(route,plan(self.data,self.req))
        self.assertEqual(route["fuelKm"],200)
        self.assertEqual(len(route["itinerary"]),4)
        self.assertFalse(route["gpxAllowed"])
        self.assertEqual(route["geojson"]["features"][0]["geometry"]["coordinates"][0],[-75.58,6.24])

    def test_disconnect(self):
        self.data["edges"]=[]
        self.assertRaises(ValueError,plan,self.data,self.req)

    def test_limits(self):
        for change in [dict(dailyKm=1),dict(fuelKm=4),dict(days=0),dict(stops=[1]),
                       dict(message="Invent coordinates"),dict(unpaved=101),dict(days=True)]:
            self.assertRaises(ValueError,plan,self.data,self.req|change)

    def test_api(self):
        with HTTPServer(("127.0.0.1",0),service(self.data)) as server:
            t = threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            def call(path,body=None):
                req = Request(f"http://127.0.0.1:{server.server_port}/api/"+path,
                    json.dumps(body).encode() if body else None,{"Content-Type":"application/json"})
                with urlopen(req,timeout=3) as r:
                    return json.load(r)
            try:
                with urlopen(f"http://127.0.0.1:{server.server_port}/",timeout=3) as response:
                    self.assertIn(b"Antioquia route lab",response.read())
                self.assertEqual(len(call("destinations")),5)
                self.assertEqual(call("destinations/1")["node"],1)
                route = call("routes/plan",self.req)
                key = "routes/"+route["id"]
                self.assertEqual(call(key),route)
                self.assertEqual(call(key+"/geojson"),route["geojson"])
                self.assertEqual(call("agents/chat",self.req)["mode"],"offline-rules")
                with self.assertRaises(HTTPError) as error:
                    call(key+"/gpx")
                error.exception.close()
                self.assertEqual(error.exception.code,409)
            finally:
                server.shutdown()
                t.join()
