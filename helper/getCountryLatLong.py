import os
import json
import traceback
from geopy.geocoders import Nominatim
from copy import deepcopy

geolocator = Nominatim()
country_data = {}

with open("helper/country_data.json", "r") as rj:
    country_data = json.load(rj)


def getLatLong(country_name):
    latitude = ""
    longitude = ""
    try:
        location = geolocator.geocode(country_name)
        latitude = location.raw.get("lat", "")
        longitude = location.raw.get("lon", "")
    except Exception as e:
        print "\n Error in getLatLong : ", traceback.format_exc()
    return latitude, longitude

def addCountryLatLong(geographic_data):
    geo_data = deepcopy(geographic_data)
    if "source_link" in geo_data: del geo_data["source_link"]
    source_link_data = geographic_data.get("source_link",[])
    for continent, country_codes in geo_data.items():
        updated_code_details = []
        for each_code in country_codes:
            LatLongInfo = { "name":"","code":"","latitude" : "","longitude" : ""}
            LatLongInfo["code"] = each_code
            updated_code_details.append(LatLongInfo)
        geo_data[continent] = getCountryLatLong(updated_code_details)
    geo_data["source_link"] = source_link_data
    # print json.dumps(geo_data, indent=4)
    return geo_data

def getCountryLatLong(country_code_details):
    try:
        for index, each_code in enumerate(country_code_details):
            matched_country = filter(lambda x: x["code"] == each_code["code"], country_data)
            if matched_country and matched_country[0].get("latitude",""):
                each_code = matched_country[0]
            else:
                each_code["latitude"], each_code["longitude"] = getLatLong(each_code["code"])
            country_code_details[index] = each_code
    except Exception as e:
        print "\n Error in getCountryLatLong : ", traceback.format_exc()
    return country_code_details

if __name__ == "__main__":
    country_name, latitude, longitude = getCountryLatLong("JP")
    print "\n country_name : ",country_name
    print "\n latitude : ",latitude
    print "\n longitude : ",longitude
