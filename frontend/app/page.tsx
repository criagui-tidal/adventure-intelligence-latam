'use client'
import {useState,useRef,useEffect} from 'react'
import type {FeatureCollection,LineString} from 'geojson'

type Route = {
  id:string; km:number; geojson:FeatureCollection<LineString>
  evidence:{source:string;license:string;retrieved_at:string}
  warnings:string[]
  itinerary:{day:number;start:string;end:string;km:number;surfaceKm:Record<string,number>;
    pois:{name:string;category:string}[]}[]
}

function Track({route}:{route:Route}) {
  const ref = useRef<HTMLDivElement>(null)
  const [error,setError] = useState(false)
  useEffect(()=>{
    let disposed=false
    let cleanup=()=>{}
    import('maplibre-gl').then(({Map,LngLatBounds})=>{
      if(disposed || !ref.current)return
      const map=new Map({container:ref.current,style:{version:8,sources:{},layers:[
        {id:'paper',type:'background','paint':{'background-color':'#e2e9df'}}
      ]}})
      cleanup=()=>map.remove()
      map.on('load',()=>{
        const bounds=new LngLatBounds()
        route.geojson.features.forEach(f=>f.geometry.coordinates.forEach(([x,y])=>bounds.extend([x,y])))
        map.addSource('trip',{type:'geojson',data:route.geojson})
        map.addLayer({id:'line',type:'line',source:'trip',paint:{'line-width':6,
          'line-color':['match',['get','day'],1,'#005747',2,'#e57531',3,'#39499b',4,'#952957','#33635d']}})
        map.fitBounds(bounds,{padding:48,duration:0,maxZoom:15})
      })
    }).catch(()=>{if(!disposed)setError(true)})
    return ()=>{disposed=true;cleanup()}
  },[route])
  return error?<p>WebGL unavailable. Use the itinerary below.</p>:<div className="map" ref={ref}/>
}

export default function Page(){
  const [route,setRoute]=useState<Route>()
  const [status,setStatus]=useState('')
  const [pending,setPending]=useState(false)
  async function submit(e:React.FormEvent<HTMLFormElement>){
    e.preventDefault()
    const form=new FormData(e.currentTarget)
    const body:Record<string,unknown>=Object.fromEntries(form)
    for(const key of ['days','dailyKm','fuelKm','unpaved'])body[key]=Number(body[key])
    setRoute(undefined);setPending(true);setStatus('')
    try{
      const response=await fetch('/api/routes/plan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
      const data=await response.json()
      if(!response.ok)throw new Error(data.error||data.title||'Planner unavailable')
      setRoute(data)
    }catch(err){setStatus(err instanceof Error?err.message:'Planner unavailable')}
    finally{setPending(false)}
  }
  return <main>
    <header>ADVENTURE INTELLIGENCE　/　LATAM</header>
    <div className="columns">
    <form onSubmit={submit}>
      <small>ANTIOQUIA · LOCAL PILOT</small>
      <h1>Plan a ride</h1>
      <label>Start and daily stops in order<textarea name="message" required maxLength={1000}
        defaultValue="From Medellín to Mirador, Campamento, Posada and Valle"/></label>
      <label>Motorcycle<input name="motorcycle" defaultValue="Himalayan 450" required maxLength={100}/></label>
      <div className="fields">{([['days','Days',4,1,7],['unpaved','Unpaved %',50,0,100],
        ['dailyKm','Daily limit · km',100,1,600],['fuelKm','Tank range · km',200,1,600]] as const)
        .map(([name,title,value,min,max])=><label key={name}>{title}<input type="number" required
          name={name} min={min} max={max} defaultValue={value}/></label>)}</div>
      <button disabled={pending}>{pending?'Planning…':'Preview itinerary →'}</button>
      <p role="alert">{status}</p>
    </form>
    <section><small>UNVERIFIED · NOT FOR NAVIGATION</small>
      {!route?<><h2>Explore the pilot</h2><p>The default graph uses synthetic places and roads. Preview the sample or reorder the stops. Numeric fields override text preferences.</p></>:
      <><h2>{route.km} km · {route.itinerary.length} days</h2>
      <Track route={route}/><p>Track only · No basemap · {route.evidence.source} · {route.evidence.license} · {route.evidence.retrieved_at}</p>
      <a href="https://www.openstreetmap.org/copyright">OSM attribution and licensing</a>
      {route.itinerary.map(d=><article key={d.day}><strong>{d.day} / {d.start} → {d.end} · {d.km} km</strong>
        <p>{Object.entries(d.surfaceKm).map(([k,v])=>k+' '+v+' km').join(' · ')}</p>
        {d.pois.map(p=>p.name+' ('+p.category+')').join(', ')}</article>)}
      {route.warnings.map(w=><p key={w}>{w}</p>)}
      <a download="unverified.geojson" href={'/api/routes/'+route.id+'/geojson'}>Download GeoJSON</a> · GPX blocked
      </>}
    </section></div>
  </main>
}
