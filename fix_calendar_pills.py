import io

path = "/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/HomeScreen.tsx"

with io.open(path, "r", encoding="utf-8") as f:
    src = f.read()

# --- Trips function: lines ~69-70 ---
old_trips = """        startingDay: date === e.startKey,
        endingDay: date === e.endKey,
        color: typeColorMap[e.tripType] ?? COLORS.primary,"""

new_trips = """        startingDay: true,
        endingDay: true,
        color: typeColorMap[e.tripType] ?? COLORS.primary,"""

# --- Yard Period function: lines ~95-96 ---
old_yard = """        startingDay: key === startKey,
        endingDay: key === endKey,
        color,"""

new_yard = """        startingDay: true,
        endingDay: true,
        color,"""

c1 = src.count(old_trips)
c2 = src.count(old_yard)

if c1 != 1 or c2 != 1:
    print("ABORT: expected 1 match each. Trips=%d, Yard=%d. No changes made." % (c1, c2))
    raise SystemExit(1)

src = src.replace(old_trips, new_trips).replace(old_yard, new_yard)

with io.open(path, "w", encoding="utf-8") as f:
    f.write(src)

print("SUCCESS: both calendars set to per-day pills.")
