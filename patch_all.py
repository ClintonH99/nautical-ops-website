"""
MASTER PATCH — runs all fixes in one go:
  HomeScreen:       restore Trips/Yard Period toggle, multi-period calendar bars, remove Yard Period from trips legend
  MaintenanceHome:  remove Yard Period from categories
  VesselCrewSafety: add Pre-Departure Checklist
"""

import re

BASE = '/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/'

def patch(filename, changes):
    path = BASE + filename
    with open(path, 'r') as f:
        c = f.read()
    applied = 0
    for label, old, new in changes:
        if old in c:
            c = c.replace(old, new)
            print(f'  ✅ {label}')
            applied += 1
        elif new in c or (new == '' and old not in c):
            print(f'  ✅ {label} (already applied)')
            applied += 1
        else:
            print(f'  ⚠️  {label} — not found, check manually')
    with open(path, 'w') as f:
        f.write(c)
    return applied

# ════════════════════════════════════════════════
# 1. HomeScreen.tsx
# ════════════════════════════════════════════════
print('\n── HomeScreen.tsx ──')

path_home = BASE + 'HomeScreen.tsx'
with open(path_home, 'r') as f:
    home = f.read()

# 1a. Restore calendarMode state
home = home.replace(
    "  const calendarMode = 'trips';",
    "  const [calendarMode, setCalendarMode] = useState<'trips' | 'yardPeriod'>('trips');"
)
# (idempotent if already restored)

# 1b. Remove YARD_PERIOD from TRIP_TYPE_LABELS
home = home.replace("  YARD_PERIOD: 'Yard Period',\n", '')
home = home.replace('  YARD_PERIOD: "Yard Period",\n', '')

# 1c. Rewrite getMarkedDatesFromTrips — multi-period + filter YARD_PERIOD
old_trips_fn = re.search(
    r'function getMarkedDatesFromTrips\(trips: Trip\[\], typeColorMap: Record<string, string>\): MarkedDates \{.*?\n\}',
    home, re.DOTALL
)
new_trips_fn = (
    "function getMarkedDatesFromTrips(trips: Trip[], typeColorMap: Record<string, string>): MarkedDates {\n"
    "  const byDate: Record<string, Array<{ tripType: string; startKey: string; endKey: string }>> = {};\n"
    "  const visibleTrips = trips.filter((t) => t.type !== 'YARD_PERIOD');\n"
    "  visibleTrips.forEach((trip) => {\n"
    "    const startKey = trip.startDate.slice(0, 10);\n"
    "    const endKey = trip.endDate.slice(0, 10);\n"
    "    const start = parseLocalDate(trip.startDate);\n"
    "    const end = parseLocalDate(trip.endDate);\n"
    "    for (let d = new Date(start.getTime()); d <= end; d.setDate(d.getDate() + 1)) {\n"
    "      const key = toYYYYMMDD(d);\n"
    "      if (!byDate[key]) byDate[key] = [];\n"
    "      byDate[key].push({ tripType: trip.type, startKey, endKey });\n"
    "    }\n"
    "  });\n"
    "  const marked: MarkedDates = {};\n"
    "  Object.entries(byDate).forEach(([date, entries]) => {\n"
    "    const seen = new Set<string>();\n"
    "    const periods = entries\n"
    "      .filter((e) => { if (seen.has(e.tripType)) return false; seen.add(e.tripType); return true; })\n"
    "      .map((e) => ({\n"
    "        startingDay: date === e.startKey,\n"
    "        endingDay: date === e.endKey,\n"
    "        color: typeColorMap[e.tripType] ?? COLORS.primary,\n"
    "      }));\n"
    "    (marked as any)[date] = { periods };\n"
    "  });\n"
    "  return marked;\n"
    "}"
)
if old_trips_fn:
    home = home[:old_trips_fn.start()] + new_trips_fn + home[old_trips_fn.end():]
    print('  ✅ Rewrote getMarkedDatesFromTrips (multi-period + no YARD_PERIOD)')
else:
    print('  ⚠️  getMarkedDatesFromTrips not matched')

# 1d. Rewrite getMarkedDatesFromYardPeriodTrips — multi-period
old_yard_fn = re.search(
    r'function getMarkedDatesFromYardPeriodTrips\(.*?\n\}',
    home, re.DOTALL
)
new_yard_fn = (
    "function getMarkedDatesFromYardPeriodTrips(\n"
    "  trips: Trip[],\n"
    "  defaultColor: string,\n"
    "  getDeptColor: (dept: string) => string\n"
    "): MarkedDates {\n"
    "  const yardTrips = trips.filter((t) => t.type === 'YARD_PERIOD');\n"
    "  const marked: MarkedDates = {};\n"
    "  yardTrips.forEach((trip) => {\n"
    "    const color = trip.department ? getDeptColor(trip.department) : defaultColor;\n"
    "    const startKey = trip.startDate.slice(0, 10);\n"
    "    const endKey = trip.endDate.slice(0, 10);\n"
    "    const start = parseLocalDate(trip.startDate);\n"
    "    const end = parseLocalDate(trip.endDate);\n"
    "    for (let d = new Date(start.getTime()); d <= end; d.setDate(d.getDate() + 1)) {\n"
    "      const key = toYYYYMMDD(d);\n"
    "      if (!(marked as any)[key]) (marked as any)[key] = { periods: [] };\n"
    "      (marked as any)[key].periods.push({\n"
    "        startingDay: key === startKey,\n"
    "        endingDay: key === endKey,\n"
    "        color,\n"
    "      });\n"
    "    }\n"
    "  });\n"
    "  return marked;\n"
    "}"
)
if old_yard_fn:
    home = home[:old_yard_fn.start()] + new_yard_fn + home[old_yard_fn.end():]
    print('  ✅ Rewrote getMarkedDatesFromYardPeriodTrips (multi-period)')
else:
    print('  ⚠️  getMarkedDatesFromYardPeriodTrips not matched')

# 1e. Switch to multi-period
if 'markingType="period"' in home:
    home = home.replace('markingType="period"', 'markingType="multi-period"')
    print('  ✅ Changed markingType to multi-period')
elif 'markingType="multi-period"' in home:
    print('  ✅ markingType already multi-period')

# 1f. Restore toggle buttons if missing
if 'calendarModeRow' not in home:
    old_accent = (
        "                <View\n"
        "                  style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}\n"
        "                />"
    )
    new_with_toggle = (
        "                <View style={styles.calendarModeRow}>\n"
        "                    <TouchableOpacity\n"
        "                      style={[styles.calendarModeBtn, { backgroundColor: calendarMode === 'trips' ? themeColors.surfaceAlt : 'transparent', borderColor: calendarMode === 'trips' ? CALENDAR_ACCENT : themeColors.surfaceAlt }]}\n"
        "                      onPress={() => setCalendarMode('trips')} activeOpacity={0.7}\n"
        "                    >\n"
        "                      <Text style={[styles.calendarModeBtnText, { color: calendarMode === 'trips' ? themeColors.textPrimary : themeColors.textSecondary }]}>Trips</Text>\n"
        "                    </TouchableOpacity>\n"
        "                    <TouchableOpacity\n"
        "                      style={[styles.calendarModeBtn, { backgroundColor: calendarMode === 'yardPeriod' ? themeColors.surfaceAlt : 'transparent', borderColor: calendarMode === 'yardPeriod' ? CALENDAR_ACCENT : themeColors.surfaceAlt }]}\n"
        "                      onPress={() => setCalendarMode('yardPeriod')} activeOpacity={0.7}\n"
        "                    >\n"
        "                      <Text style={[styles.calendarModeBtnText, { color: calendarMode === 'yardPeriod' ? themeColors.textPrimary : themeColors.textSecondary }]}>Yard Period</Text>\n"
        "                    </TouchableOpacity>\n"
        "                  </View>\n"
        "                <View\n"
        "                  style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}\n"
        "                />"
    )
    if old_accent in home:
        home = home.replace(old_accent, new_with_toggle)
        print('  ✅ Restored Trips/Yard Period toggle buttons')
    else:
        print('  ⚠️  Toggle button injection point not found')
else:
    print('  ✅ Toggle buttons already present')

# 1g. Add calendarModeRow styles if missing
if 'calendarModeRow:' not in home:
    home = home.replace(
        '  tripsCalendarTitle: {',
        "  calendarModeRow: { flexDirection: 'row', gap: 8, marginBottom: 8 },\n  calendarModeBtn: { paddingVertical: 8, paddingHorizontal: 14, borderRadius: 8, borderWidth: 1 },\n  calendarModeBtnText: { fontSize: 13, fontWeight: '600' },\n  tripsCalendarTitle: {"
    )
    print('  ✅ Added calendarModeRow styles')
else:
    print('  ✅ Styles already present')

# 1h. Restore see trips navigation
home = home.replace(
    "                  navigation.navigate('UpcomingTrips')",
    "                  navigation.navigate(calendarMode === 'trips' ? 'UpcomingTrips' : 'YardPeriodTrips')"
)
# 1i. Restore see trips label
home = home.replace(
    "    {'See trips'}",
    "    {calendarMode === 'trips' ? 'See trips' : 'See yard periods'}"
)

with open(path_home, 'w') as f:
    f.write(home)
print('  ✅ HomeScreen.tsx saved')


# ════════════════════════════════════════════════
# 2. MaintenanceHomeScreen.tsx
# ════════════════════════════════════════════════
print('\n── MaintenanceHomeScreen.tsx ──')
patch('MaintenanceHomeScreen.tsx', [
    (
        'Remove Yard Period from Maintenance categories',
        "  { icon: '🏗️', label: 'Yard Period', nav: 'YardPeriodTrips' as const },\n",
        ''
    ),
])


# ════════════════════════════════════════════════
# 3. VesselCrewSafetyScreen.tsx
# ════════════════════════════════════════════════
print('\n── VesselCrewSafetyScreen.tsx ──')
patch('VesselCrewSafetyScreen.tsx', [
    (
        'Add Pre-Departure Checklist to safety screen',
        "  { icon: '📍', label: 'Muster Station & Duties', nav: 'MusterStation' as const, enabled: true },",
        "  { icon: '✅', label: 'Pre-Departure Checklist', nav: 'PreDepartureChecklist' as const, enabled: true },\n  { icon: '📍', label: 'Muster Station & Duties', nav: 'MusterStation' as const, enabled: true },"
    ),
])


print('\n✅ All patches complete — ready to push')
