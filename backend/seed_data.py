"""Seed data aligned with index.html STATIONS and TRAINS."""

STATIONS = [
    "New Delhi",
    "Mumbai Central",
    "Chennai Central",
    "Kolkata",
    "Bangalore",
    "Hyderabad",
    "Ahmedabad",
    "Pune",
    "Jaipur",
    "Lucknow",
    "Bhopal",
    "Patna",
    "Varanasi",
    "Goa",
    "Chandigarh",
]

TRAINS = [
    {"id": "T001", "name": "Rajdhani Express", "from_station": "New Delhi", "to_station": "Mumbai Central", "dep": "16:00", "arr": "08:30", "duration": "16h 30m"},
    {"id": "T002", "name": "Shatabdi Express", "from_station": "New Delhi", "to_station": "Chandigarh", "dep": "07:15", "arr": "10:45", "duration": "3h 30m"},
    {"id": "T003", "name": "Duronto Express", "from_station": "Mumbai Central", "to_station": "Kolkata", "dep": "20:00", "arr": "22:30", "duration": "26h 30m"},
    {"id": "T004", "name": "Garib Rath", "from_station": "Chennai Central", "to_station": "Bangalore", "dep": "06:00", "arr": "11:30", "duration": "5h 30m"},
    {"id": "T005", "name": "Vande Bharat", "from_station": "New Delhi", "to_station": "Varanasi", "dep": "06:00", "arr": "14:00", "duration": "8h 00m"},
    {"id": "T006", "name": "Tamil Nadu Express", "from_station": "Chennai Central", "to_station": "New Delhi", "dep": "22:00", "arr": "06:30", "duration": "32h 30m"},
    {"id": "T007", "name": "Deccan Queen", "from_station": "Mumbai Central", "to_station": "Pune", "dep": "07:15", "arr": "10:30", "duration": "3h 15m"},
    {"id": "T008", "name": "Howrah Mail", "from_station": "Chennai Central", "to_station": "Kolkata", "dep": "23:50", "arr": "04:00", "duration": "28h 10m"},
    {"id": "T009", "name": "Kerala Express", "from_station": "New Delhi", "to_station": "Bangalore", "dep": "11:30", "arr": "05:00", "duration": "17h 30m"},
    {"id": "T010", "name": "Golden Temple Mail", "from_station": "Mumbai Central", "to_station": "Ahmedabad", "dep": "21:00", "arr": "05:30", "duration": "8h 30m"},
]

