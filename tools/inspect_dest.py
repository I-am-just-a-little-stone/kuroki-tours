import sys
sys.path.insert(0,'tools')
import destinations_data as d
print(len(d.DESTINATIONS), len(d.REGIONS))
print(d.DESTINATIONS[0])
print('has page', [x for x in d.DESTINATIONS if len(x)>5][:3])
