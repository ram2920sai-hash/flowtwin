"""Seeded discrete-event model. All times are minutes, all food counts portions.

Each person joins a FIFO serving queue, then a FIFO seat queue. A serving
station and a seat are finite resources. A person's meal releases a seat.
Only attendees with a prepared portion enter service. This is a model, not
a measurement or a forecast trained on college data.
"""
import heapq
import math
import random
from bisect import bisect_right

DEFAULTS = dict(students=180, serving_points=3, service_seconds=45, seats=96,
                dining_minutes=15, arrival_minutes=30, prepared_portions=200,
                pattern='lunch_rush', seed=42)

def validate(raw):
    if not isinstance(raw, dict):
        raise ValueError('Simulation settings must be a JSON object.')
    settings = DEFAULTS.copy()
    limits = dict(students=(1,1000), serving_points=(1,8), service_seconds=(10,180),
                  seats=(6,600), dining_minutes=(3,60), arrival_minutes=(1,120),
                  prepared_portions=(0,1500), seed=(0,1000000))
    for key,(low,high) in limits.items():
        value = raw.get(key, settings[key])
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or int(value)!=value or not low<=value<=high:
            raise ValueError(f'{key.replace("_"," ").title()} must be a whole number from {low} to {high}.')
        settings[key]=int(value)
    settings['pattern']=raw.get('pattern',settings['pattern'])
    if settings['pattern'] not in ['uniform','lunch_rush','all_at_once']:
        raise ValueError('Choose a valid arrival pattern.')
    return settings

def run(raw):
    s=validate(raw)
    rng=random.Random(s['seed'])
    arrivals=[]
    for _ in range(s['students']):
        if s['pattern']=='all_at_once': t=0.0
        elif s['pattern']=='uniform': t=rng.uniform(0,s['arrival_minutes'])
        else: t=rng.triangular(0,s['arrival_minutes'],s['arrival_minutes']*.35)
        arrivals.append(t)
    arrivals.sort()
    stations=[(0.0,n) for n in range(s['serving_points'])]
    seats=[(0.0,n) for n in range(s['seats'])]
    heapq.heapify(stations);heapq.heapify(seats)
    people=[]
    served=min(s['students'],s['prepared_portions'])
    for n,arrival in enumerate(arrivals[:served]):
        free,station=heapq.heappop(stations)
        start=max(free,arrival)
        finish=start+s['service_seconds']/60
        heapq.heappush(stations,(finish,station))
        free,seat=heapq.heappop(seats)
        seated=max(finish,free)
        leave=seated+s['dining_minutes']
        heapq.heappush(seats,(leave,seat))
        people.append(dict(id=n,arrival=arrival,start=start,finish=finish,seated=seated,leave=leave,station=station,seat=seat))
    waits=[p['start']-p['arrival']+p['seated']-p['finish'] for p in people]
    waits.sort()
    food_waits=[p['start']-p['arrival'] for p in people]
    seat_waits=[p['seated']-p['finish'] for p in people]
    last=max((p['leave'] for p in people),default=s['arrival_minutes'])
    times=sorted(set([0.0,last]+[p[k] for p in people for k in ['arrival','start','finish','seated','leave']]))
    events=[]
    for p in people:
        events.extend([(p['arrival'],1,0,0),(p['start'],-1,0,0),(p['finish'],0,1,0),(p['seated'],0,-1,1),(p['leave'],0,0,-1)])
    grouped={}
    for t,a,b,c in events:
        row=grouped.setdefault(t,[0,0,0]);row[0]+=a;row[1]+=b;row[2]+=c
    counters=[0,0,0]; max_queue=max_seat_queue=peak_seats=0
    event_times=[];values=[]
    for t in sorted(grouped):
        counters=[a+b for a,b in zip(counters,grouped[t])]
        max_queue=max(max_queue,counters[0]);max_seat_queue=max(max_seat_queue,counters[1]);peak_seats=max(peak_seats,counters[2])
        event_times.append(t);values.append(counters[:])
    series=[]
    step=max(.5,math.ceil(last/180))
    for j in range(math.ceil(last/step)+1):
        t=min(last,j*step);idx=bisect_right(event_times,t)-1
        row=values[idx] if idx>=0 else [0,0,0]
        series.append(dict(time=round(t,2),queue=row[0],seat_queue=row[1],occupied=row[2]))
    avg=lambda a:round(sum(a)/len(a),2) if a else 0
    food_avg,seat_avg=avg(food_waits),avg(seat_waits)
    bottleneck='Serving capacity' if food_avg>seat_avg and food_avg>.1 else 'Seating capacity' if seat_avg>.1 else 'No significant queue'
    advice=[]
    if food_avg>.5: advice.append('Compare an extra serving point or a shorter service time using the same random seed.')
    if seat_avg>.5: advice.append('Compare more seats or staggered arrival times. Check actual aisle space before changing furniture.')
    if served<s['students']: advice.append('Prepared portions are below modeled attendance. Review attendance confirmations before preparing more food.')
    if s['prepared_portions']>s['students']: advice.append('The model has spare portions. Compare this buffer against recorded attendance and unserved leftovers.')
    if not advice: advice.append('This scenario has little congestion. Try a higher attendance to test its limits.')
    return dict(settings=s,summary=dict(avg_wait=avg(waits),p95_wait=round(waits[min(len(waits)-1,math.ceil(len(waits)*.95)-1)],2) if waits else 0,
                 serving_wait=food_avg,seat_wait=seat_avg,max_queue=max_queue,max_seat_queue=max_seat_queue,peak_seats=peak_seats,
                 served=served,unserved=s['students']-served,leftover_portions=max(0,s['prepared_portions']-served),
                 completion_minutes=round(last,2),bottleneck=bottleneck),
                people=[{k:round(v,4) if isinstance(v,float) else v for k,v in p.items()} for p in people],
                timeline=series,advice=advice,assumptions=['FIFO queues; identical fixed service times; one portion per attendee.',
                'Seats are interchangeable; everyone remains seated for the configured dining time.',
                'Walking time, breakdowns, second servings and real-time sensor data are excluded.',
                'Model layout and capacity are editable assumptions, not a measured floor plan.'])
