import json

d = json.load(open("/home/dataarchive/Downloads/application-manager-502313-bbc5477ce629.json"))
print("[gcal]")
print('calendar_id = "PASTE_YOUR_CALENDAR_ID_HERE"')
print()
print("[gcal.service_account]")
for k, v in d.items():
    print(f"{k} = {json.dumps(v)}")
