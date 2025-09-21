[]'@ | Out-File .\backend\events.json -Encoding UTF8

@'
from flask import Flask, request, jsonify
from flask_cors import CORS
import json, os, uuid

app = Flask(__name__)
CORS(app)

DATA_FILE = 'events.json'

def load_events():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE,'r',encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_events(events):
    with open(DATA_FILE,'w',encoding='utf-8') as f:
        json.dump(events,f,ensure_ascii=False,indent=2)

@app.route('/api/events', methods=['GET'])
def list_events():
    month = request.args.get('month')  # YYYY-MM
    events = load_events()
    if month:
        prefix = month + '-'
        events = [e for e in events if e['dateKey'].startswith(prefix)]
    return jsonify(events)

@app.route('/api/events', methods=['POST'])
def add_event():
    data = request.get_json()
    new_event = {
        "id": str(uuid.uuid4()),
        "title": data.get("title",""),
        "start": data["start"],
        "end": data["end"],
        "dateKey": data["dateKey"],
        "category": data.get("category","default"),
        "note": data.get("note","")
    }
    events = load_events()
    events.append(new_event)
    save_events(events)
    return jsonify(new_event), 201

@app.route('/api/events/<event_id>', methods=['PUT'])
def update_event(event_id):
    data = request.get_json()
    events = load_events()
    for i,e in enumerate(events):
        if e['id']==event_id:
            events[i].update({
                "title": data.get("title", e['title']),
                "start": data.get("start", e['start']),
                "end": data.get("end", e['end']),
                "dateKey": data.get("dateKey", e['dateKey']),
                "category": data.get("category", e.get("category","default")),
                "note": data.get("note", e.get("note",""))
            })
            save_events(events)
            return jsonify(events[i])
    return jsonify({"error":"not found"}),404

@app.route('/api/events/<event_id>', methods=['DELETE'])
def delete_event(event_id):
    events = load_events()
    new_events = [e for e in events if e['id']!=event_id]
    if len(new_events)==len(events):
        return jsonify({"error":"not found"}),404
    save_events(new_events)
    return jsonify({"status":"deleted"})

if __name__ == '__main__':
    # ポートはフロントの fetch と一致 (http://localhost:5001)
    app.run(debug=True, port=5001)
