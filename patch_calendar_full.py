"""
Patches HomeScreen.tsx:
1. Restores Trips / Yard Period toggle buttons
2. Restores calendarMode state
3. Switches to markingType="multi-period" so bars show under dates on web + iOS
4. Rewrites getMarkedDatesFromTrips - filters YARD_PERIOD, uses periods array
5. Rewrites getMarkedDatesFromYardPeriodTrips - uses periods array
6. Removes YARD_PERIOD from Trips legend
"""

path = '/Users/clintonhandford/Desktop/nautical-ops/yachy-app/src/screens/HomeScreen.tsx'

with open(path, 'r') as f:
    c = f.read()

fixes = 0

# ── 1. Restore calendarMode state ────────────────────────────────────────────
old_state = "  const calendarMode = 'trips';"
new_state = "  const [calendarMode, setCalendarMode] = useState<'trips' | 'yardPeriod'>('trips');"
if old_state in c:
    c = c.replace(old_state, new_state)
    print('✅ 1. Restored calendarMode state')
    fixes += 1
elif "useState<'trips' | 'yardPeriod'>" in c:
    print('✅ 1. calendarMode state already correct')
    fixes += 1
else:
    print('⚠️  1. calendarMode state not found - check HomeScreen manually')

# ── 2. Remove YARD_PERIOD from TRIP_TYPE_LABELS ──────────────────────────────
for old, new in [
    ("  YARD_PERIOD: 'Yard Period',\n", ''),
    ("  YARD_PERIOD: \"Yard Period\",\n", ''),
]:
    if old in c:
        c = c.replace(old, new)
        print('✅ 2. Removed YARD_PERIOD from TRIP_TYPE_LABELS')
        fixes += 1
        break
else:
    if 'YARD_PERIOD' not in c.split('TRIP_TYPE_LABELS')[1].split('}')[0] if 'TRIP_TYPE_LABELS' in c else True:
        print('✅ 2. YARD_PERIOD already removed from labels')
        fixes += 1
    else:
        print('⚠️  2. Could not remove YARD_PERIOD from TRIP_TYPE_LABELS')

# ── 3. Rewrite getMarkedDatesFromTrips ───────────────────────────────────────
import re

old_trips_fn = re.search(
    r'function getMarkedDatesFromTrips\(trips: Trip\[\], typeColorMap: Record<string, string>\): MarkedDates \{.*?\n\}',
    c, re.DOTALL
)
new_trips_fn = """function getMarkedDatesFromTrips(trips: Trip[], typeColorMap: Record<string, string>): MarkedDates {
  const byDate: Record<string, Array<{ tripType: string; startKey: string; endKey: string }>> = {};
  // Filter out yard period — they appear on the Yard Period calendar tab only
  const visibleTrips = trips.filter((t) => t.type !== 'YARD_PERIOD');
  visibleTrips.forEach((trip) => {
    const startKey = trip.startDate.slice(0, 10);
    const endKey = trip.endDate.slice(0, 10);
    const start = parseLocalDate(trip.startDate);
    const end = parseLocalDate(trip.endDate);
    for (let d = new Date(start.getTime()); d <= end; d.setDate(d.getDate() + 1)) {
      const key = toYYYYMMDD(d);
      if (!byDate[key]) byDate[key] = [];
      byDate[key].push({ tripType: trip.type, startKey, endKey });
    }
  });
  const marked: MarkedDates = {};
  Object.entries(byDate).forEach(([date, entries]) => {
    const seen = new Set<string>();
    const periods = entries
      .filter((e) => { if (seen.has(e.tripType)) return false; seen.add(e.tripType); return true; })
      .map((e) => ({
        startingDay: date === e.startKey,
        endingDay: date === e.endKey,
        color: typeColorMap[e.tripType] ?? COLORS.primary,
      }));
    (marked as any)[date] = { periods };
  });
  return marked;
}"""

if old_trips_fn:
    c = c[:old_trips_fn.start()] + new_trips_fn + c[old_trips_fn.end():]
    print('✅ 3. Rewrote getMarkedDatesFromTrips (multi-period + no YARD_PERIOD)')
    fixes += 1
else:
    print('⚠️  3. getMarkedDatesFromTrips not found')

# ── 4. Rewrite getMarkedDatesFromYardPeriodTrips ─────────────────────────────
old_yard_fn = re.search(
    r'function getMarkedDatesFromYardPeriodTrips\(.*?\n\}',
    c, re.DOTALL
)
new_yard_fn = """function getMarkedDatesFromYardPeriodTrips(
  trips: Trip[],
  defaultColor: string,
  getDeptColor: (dept: string) => string
): MarkedDates {
  const yardTrips = trips.filter((t) => t.type === 'YARD_PERIOD');
  const marked: MarkedDates = {};
  yardTrips.forEach((trip) => {
    const color = trip.department ? getDeptColor(trip.department) : defaultColor;
    const startKey = trip.startDate.slice(0, 10);
    const endKey = trip.endDate.slice(0, 10);
    const start = parseLocalDate(trip.startDate);
    const end = parseLocalDate(trip.endDate);
    for (let d = new Date(start.getTime()); d <= end; d.setDate(d.getDate() + 1)) {
      const key = toYYYYMMDD(d);
      if (!(marked as any)[key]) (marked as any)[key] = { periods: [] };
      (marked as any)[key].periods.push({
        startingDay: key === startKey,
        endingDay: key === endKey,
        color,
      });
    }
  });
  return marked;
}"""

if old_yard_fn:
    c = c[:old_yard_fn.start()] + new_yard_fn + c[old_yard_fn.end():]
    print('✅ 4. Rewrote getMarkedDatesFromYardPeriodTrips (multi-period)')
    fixes += 1
else:
    print('⚠️  4. getMarkedDatesFromYardPeriodTrips not found')

# ── 5. Switch to markingType="multi-period" ──────────────────────────────────
if 'markingType="period"' in c:
    c = c.replace('markingType="period"', 'markingType="multi-period"')
    print('✅ 5. Changed markingType to multi-period')
    fixes += 1
elif 'markingType="multi-period"' in c:
    print('✅ 5. markingType already multi-period')
    fixes += 1
else:
    print('⚠️  5. markingType not found')

# ── 6. Restore toggle buttons in JSX ────────────────────────────────────────
# Check if the calendarModeRow already exists
if 'calendarModeRow' in c:
    print('✅ 6. Toggle buttons already present')
    fixes += 1
else:
    # The accent bar is still there - add the mode row before it
    old_accent = """                <View
                  style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}
                />"""
    new_accent = """                <View style={styles.calendarModeRow}>
                    <TouchableOpacity
                      style={[
                        styles.calendarModeBtn,
                        {
                          backgroundColor: calendarMode === 'trips' ? themeColors.surfaceAlt : 'transparent',
                          borderColor: calendarMode === 'trips' ? CALENDAR_ACCENT : themeColors.surfaceAlt,
                        },
                      ]}
                      onPress={() => setCalendarMode('trips')}
                      activeOpacity={0.7}
                    >
                      <Text style={[styles.calendarModeBtnText, { color: calendarMode === 'trips' ? themeColors.textPrimary : themeColors.textSecondary }]}>
                        Trips
                      </Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                      style={[
                        styles.calendarModeBtn,
                        {
                          backgroundColor: calendarMode === 'yardPeriod' ? themeColors.surfaceAlt : 'transparent',
                          borderColor: calendarMode === 'yardPeriod' ? CALENDAR_ACCENT : themeColors.surfaceAlt,
                        },
                      ]}
                      onPress={() => setCalendarMode('yardPeriod')}
                      activeOpacity={0.7}
                    >
                      <Text style={[styles.calendarModeBtnText, { color: calendarMode === 'yardPeriod' ? themeColors.textPrimary : themeColors.textSecondary }]}>
                        Yard Period
                      </Text>
                    </TouchableOpacity>
                  </View>
                <View
                  style={[styles.tripsCalendarAccent, { backgroundColor: CALENDAR_ACCENT }]}
                />"""
    if old_accent in c:
        c = c.replace(old_accent, new_accent)
        print('✅ 6. Restored Trips/Yard Period toggle buttons')
        fixes += 1
    else:
        print('⚠️  6. Could not find accent bar to insert toggle before - check JSX manually')

# ── 7. Restore See trips navigation based on calendarMode ───────────────────
if "navigation.navigate('UpcomingTrips')" in c and 'YardPeriodTrips' not in c.split('seeTripsButton')[1].split('TouchableOpacity')[1] if 'seeTripsButton' in c else True:
    # Fix the See trips button to use calendarMode
    old_nav = "                  navigation.navigate('UpcomingTrips')"
    new_nav = "                  navigation.navigate(calendarMode === 'trips' ? 'UpcomingTrips' : 'YardPeriodTrips')"
    if old_nav in c:
        c = c.replace(old_nav, new_nav)
        print('✅ 7. Restored See trips/yard periods navigation')
        fixes += 1
    else:
        print('⚠️  7. See trips navigation not found')
elif "calendarMode === 'trips' ? 'UpcomingTrips'" in c:
    print('✅ 7. See trips navigation already correct')
    fixes += 1

# ── 8. Restore See trips label ───────────────────────────────────────────────
old_label = "    {'See trips'}"
new_label = "    {calendarMode === 'trips' ? 'See trips' : 'See yard periods'}"
if old_label in c:
    c = c.replace(old_label, new_label)
    print('✅ 8. Restored See trips/yard periods label')
    fixes += 1
elif "calendarMode === 'trips' ? 'See trips'" in c:
    print('✅ 8. Label already correct')
    fixes += 1
else:
    print('⚠️  8. See trips label not found')

# ── 9. Restore StyleSheet entries if missing ─────────────────────────────────
if 'calendarModeRow' not in c:
    old_style_marker = '  tripsCalendarTitle: {'
    new_style_marker = """  calendarModeRow: { flexDirection: 'row', gap: 8, marginBottom: 8 },
  calendarModeBtn: { paddingVertical: 8, paddingHorizontal: 14, borderRadius: 8, borderWidth: 1 },
  calendarModeBtnText: { fontSize: 13, fontWeight: '600' },
  tripsCalendarTitle: {"""
    if old_style_marker in c:
        c = c.replace(old_style_marker, new_style_marker)
        print('✅ 9. Added calendarModeRow styles')
        fixes += 1
else:
    print('✅ 9. Styles already present')
    fixes += 1

with open(path, 'w') as f:
    f.write(c)

print(f'\n{"✅ All done" if fixes >= 7 else "⚠️  Some fixes may need manual attention"} — {fixes}/9 fixes applied')
