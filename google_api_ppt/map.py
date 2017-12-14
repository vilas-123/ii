# """Get the current USGS earthquake feed and add it to a DecoratedMap."""
# from __future__ import print_function
# from motionless import LatLonMarker, DecoratedMap
# from six.moves.urllib import request
# try:
#     import geojson
# except ImportError:
#     print('This example requires the geojson package')
#     quit()
# 
# # Get the geojson feed from USGS
# opener = request.urlopen('http://earthquake.usgs.gov/earthquakes/feed/v1.0'
#                          '/summary/2.5_day.geojson')
# 
# # Parse it
# gjs = geojson.loads(opener.read().decode('utf-8'))
# 
# # Prepare a map and add the points
# 
# gmap = DecoratedMap(size_x=640, size_y=440)
# for feat in gjs.features:
#     magnitude = feat['properties']['mag']
#     lon, lat, _ = feat['geometry']["coordinates"]
#     if magnitude > 2:
#         color = 'yellow'
#         size = 'small'
#     if magnitude > 5:
#         color = 'orange'
#         size = 'small'
#     if magnitude > 7:
#         color = 'red'
#         size = 'mid'
#     gmap.add_marker(LatLonMarker(lat, lon, color=color, size=size))
# 
# # print (gmap.generate_url())
# api_key='AIzaSyC6e4QPHD1aCpmo5voRhl8q_pPLk5OZWAA'
# print(gmap.generate_url()+'&key='+api_key)
# 
# url = gmap.generate_url()+'&key='+api_key

from io import BytesIO
import Image
import urllib
import json

with open('geography.json') as file_data: data = json.load(file_data)
data = data.get('data',{})
color='red'
marker_size='tiny'
label ='S'
url='https://maps.googleapis.com/maps/api/staticmap?size=500x400&scale=2&format=png&maptype=roadmap&'
i=0

l='|'
for region,countries in data.items():
    if region != 'source_link':
        if len(countries)>2:countries=countries[0:2]
        l +=('|').join(countries)+'|'

url +='''&markers=size:'''+marker_size+'''|color:'''+color+l+'''key=AIzaSyC6e4QPHD1aCpmo5voRhl8q_pPLk5OZWAA'''   
print (url,'','+++++++++++')

buffers = BytesIO(urllib.urlopen(url).read())
image = Image.open(buffers)
image.save("map.png")


# url='''https://maps.googleapis.com/maps/api/staticmap?size=600x300&format=png&maptype=roadmap'''
# l='|'
# for region,countries in data.items():
#     
#     if region != 'source_link':
#         for country in countries:
#             print(country+''','''+region)
#         
#         l +=('|').join(countries)
#         url +='''&markers=size:'''+marker_size+'''%7Ccolor:'''+color+l+'|'
#         url +='''key=AIzaSyC6e4QPHD1aCpmo5voRhl8q_pPLk5OZWAA'''
#         buffers = BytesIO(urllib.urlopen(url).read())
#         image = Image.open(buffers)
#         image.save(region+".png")

import geopandas as gpd
import matplotlib.pyplot as plt
world = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
cities = gpd.read_file(gpd.datasets.get_path('naturalearth_cities'))
# For attribute join
country_shapes = world[['geometry', 'iso_a3']]
country_names = world[['name', 'iso_a3']]
# For spatial join
countries = world[['geometry', 'name']]
countries = countries.rename(columns={'name':'country'})
print (world)
cities = cities.to_crs(world.crs)
base = world.plot(color='gray', edgecolor='black')
cities.plot(ax=base, marker='o', color='red', markersize=2)
plt.show()




