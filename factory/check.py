"""Check the Buffer connection: prints your organization and connected channels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buffer

orgs = buffer.organizations()
print("Organizaciones en Buffer:")
for o in orgs:
    print(f"  - {o['name']} ({o['id']})")
    for c in buffer.channels(o["id"]):
        print(f"      · {c['service']}: {c['name']}")
print("\nSi ves YouTube, TikTok y Facebook en la lista, la conexión está lista.")
